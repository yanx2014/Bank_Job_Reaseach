from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from ..adapters.base import FieldInspection, FormSnapshot
from ..adapters.structured import AdapterError
from ..adapters.workday import WorkdayAdapter, WorkdayStage
from .challenges import detect_playwright_challenge
from .reconcile import BrowserPageState, reconcile_page
from .tabs import close_completed_tabs


class PlaywrightUnavailableError(RuntimeError):
    pass


@dataclass(slots=True)
class _FieldReference:
    kind: str
    locator: Any = None
    option_locators: dict[str, Any] | None = None


class PlaywrightPagePort:
    """Synchronous Playwright adapter that never exposes a submit operation."""

    _CONTROL_SELECTOR = (
        'input:not([type="hidden"]):not([role="combobox"]), '
        'textarea, select, [role="combobox"], button'
    )

    def __init__(self, page: Any) -> None:
        self._page = page
        self._field_refs: dict[str, _FieldReference] = {}
        self._final_submit_field_ids: list[str] = []
        self._continue_field_ids: list[str] = []

    @property
    def url(self) -> str:
        return str(self._page.url)

    def navigate(self, url: str) -> None:
        self._page.goto(url, wait_until="domcontentloaded")

    def inventory(
        self,
        *,
        platform: str,
        application_language: str,
        cv_path: str,
        candidate_email: str,
    ) -> FormSnapshot:
        self._field_refs.clear()
        self._final_submit_field_ids.clear()
        self._continue_field_ids.clear()
        raw_controls = self._scan_controls()
        fields: list[FieldInspection] = []
        grouped_indexes: set[int] = set()

        for kind in ("radio", "checkbox"):
            groups: dict[str, list[dict[str, Any]]] = {}
            for control in raw_controls:
                if control["input_type"] == kind and control["name"]:
                    groups.setdefault(control["name"], []).append(control)
            for name, group in groups.items():
                if kind == "checkbox" and len(group) == 1:
                    continue
                grouped_indexes.update(item["index"] for item in group)
                field_id = self._unique_id(name or f"{kind}_group")
                options = tuple(item["label"] for item in group if item["label"])
                option_locators = {
                    item["label"]: item["locator"] for item in group if item["label"]
                }
                semantic = self._semantic(
                    " ".join(item["label"] for item in group), name, "", kind
                )
                fields.append(
                    FieldInspection(
                        field_id=field_id,
                        label=group[0]["group_label"] or name,
                        input_type="radio" if kind == "radio" else "checkbox_group",
                        required=any(item["required"] for item in group),
                        options=options,
                        options_complete=len(options) == len(group),
                        semantic=semantic,
                    )
                )
                self._field_refs[field_id] = _FieldReference(
                    kind="radio" if kind == "radio" else "checkbox_group",
                    option_locators=option_locators,
                )

        final_action_label = ""
        continue_action_label = ""
        for control in raw_controls:
            if control["index"] in grouped_indexes:
                continue
            semantic = self._semantic(
                control["label"],
                control["name"],
                control["autocomplete"],
                control["input_type"],
            )
            if control["input_type"] == "button" and semantic not in {
                "final_submit",
                "stage_continue",
            }:
                continue
            field_id = self._unique_id(
                control["field_id"] or control["name"] or f"field_{control['index']}"
            )
            inspection = FieldInspection(
                field_id=field_id,
                label=control["label"] or field_id,
                input_type=control["input_type"],
                required=control["required"],
                options=control["options"],
                options_complete=control["options_complete"],
                semantic=semantic,
                checked=control["checked"],
            )
            fields.append(inspection)
            self._field_refs[field_id] = _FieldReference(
                kind=control["input_type"], locator=control["locator"]
            )
            if semantic == "final_submit":
                final_action_label = inspection.label
                self._final_submit_field_ids.append(field_id)
            elif semantic == "stage_continue":
                continue_action_label = inspection.label
                self._continue_field_ids.append(field_id)

        workflow_stage = "single_page"
        workflow_step = 1
        workflow_step_count = 1
        if "workday" in platform.casefold():
            workday_stage = self._workday_stage()
            workflow_stage = workday_stage.value
            workflow_step_count = 5
            workflow_step = {
                WorkdayStage.ACCOUNT: 1,
                WorkdayStage.MY_INFORMATION: 2,
                WorkdayStage.MY_EXPERIENCE: 3,
                WorkdayStage.APPLICATION_QUESTIONS: 4,
                WorkdayStage.REVIEW: 5,
            }.get(workday_stage, 0)

        return FormSnapshot(
            origin=self._origin(),
            platform=platform,
            fields=tuple(fields),
            final_action_label=final_action_label,
            application_language=application_language,
            cv_path=cv_path,
            candidate_email=candidate_email,
            workflow_stage=workflow_stage,
            workflow_step=workflow_step,
            workflow_step_count=workflow_step_count,
            continue_action_label=continue_action_label,
        )

    def challenge_category(self) -> str | None:
        return detect_playwright_challenge(self._page)

    def fill_field(self, field_id: str, value: object) -> None:
        reference = self._field_refs.get(field_id)
        if reference is None:
            raise AdapterError(f"live field not found: {field_id}")
        if reference.kind == "button":
            raise AdapterError("button actions are forbidden during browser preparation")
        if reference.kind in {"text", "email", "tel", "date", "number", "textarea"}:
            reference.locator.fill(str(value))
        elif reference.kind == "select":
            reference.locator.select_option(label=str(value))
        elif reference.kind == "combobox":
            reference.locator.click()
            self._page.get_by_role("option", name=str(value), exact=True).click()
        elif reference.kind == "checkbox":
            reference.locator.check() if bool(value) else reference.locator.uncheck()
        elif reference.kind == "radio":
            self._select_one(reference, str(value))
        elif reference.kind == "checkbox_group":
            desired = {str(item) for item in self._as_sequence(value)}
            for option, locator in (reference.option_locators or {}).items():
                locator.check() if option in desired else locator.uncheck()
        elif reference.kind == "file":
            path = Path(str(value)).resolve()
            if not path.is_file():
                raise AdapterError(f"upload file does not exist: {path}")
            reference.locator.set_input_files(str(path))
        elif reference.kind == "password":
            raise AdapterError("credential fields require secure handoff")
        else:
            raise AdapterError(f"unsupported live field type: {reference.kind}")

    def read_field(self, field_id: str) -> object:
        reference = self._field_refs.get(field_id)
        if reference is None:
            raise AdapterError(f"live field not found: {field_id}")
        if reference.kind in {"text", "email", "tel", "date", "number", "textarea"}:
            return reference.locator.input_value()
        if reference.kind == "select":
            return reference.locator.evaluate(
                "element => element.selectedOptions[0]?.textContent?.trim() || ''"
            )
        if reference.kind == "combobox":
            try:
                return reference.locator.input_value()
            except Exception:
                return reference.locator.inner_text().strip()
        if reference.kind == "checkbox":
            return reference.locator.is_checked()
        if reference.kind == "radio":
            checked = self._checked_options(reference)
            return checked[0] if checked else ""
        if reference.kind == "checkbox_group":
            return self._checked_options(reference)
        if reference.kind == "file":
            return reference.locator.evaluate(
                "element => Array.from(element.files || []).map(file => file.name)"
            )
        return None

    def page_text(self) -> str:
        try:
            return self._page.locator("body").inner_text(timeout=5000)[:100000]
        except Exception:
            return ""

    def submit_final_action(self) -> None:
        if len(self._final_submit_field_ids) != 1:
            raise AdapterError("exactly one final submit action must be inspected")
        field_id = self._final_submit_field_ids[0]
        reference = self._field_refs.get(field_id)
        if reference is None or reference.kind != "button":
            raise AdapterError("inspected final submit action is unavailable")
        reference.locator.click()

    def advance_workflow_stage(self) -> None:
        if len(self._continue_field_ids) != 1:
            raise AdapterError("exactly one intermediate continue action must be inspected")
        field_id = self._continue_field_ids[0]
        reference = self._field_refs.get(field_id)
        if reference is None or reference.kind != "button":
            raise AdapterError("inspected intermediate continue action is unavailable")
        reference.locator.click()

    def submission_evidence(self) -> str | None:
        reconciliation = reconcile_page(self)
        if reconciliation.state is not BrowserPageState.CONFIRMATION:
            return None
        material = f"{reconciliation.page_url}\n{reconciliation.reason}".encode()
        digest = hashlib.sha256(material).hexdigest()
        return f"confirmation-page:sha256:{digest}"

    def close(self) -> None:
        self._page.close()

    def _scan_controls(self) -> list[dict[str, Any]]:
        controls = self._page.locator(self._CONTROL_SELECTOR)
        scanned: list[dict[str, Any]] = []
        for index in range(controls.count()):
            locator = controls.nth(index)
            metadata = locator.evaluate(
                r"""
                element => {
                  const id = element.id || '';
                  const explicit = id
                    ? document.querySelector(`label[for="${CSS.escape(id)}"]`)
                    : null;
                  const wrapping = element.closest('label');
                  const container = element.closest(
                    'fieldset, .field, .form-field, [data-automation-id]'
                  );
                  const nearby = container ? container.querySelector('legend, label') : null;
                  const label = element.getAttribute('aria-label') ||
                    (explicit && explicit.innerText) || (wrapping && wrapping.innerText) ||
                    (nearby && nearby.innerText) || element.getAttribute('placeholder') ||
                    element.innerText || '';
                  const legend = element.closest('fieldset')
                    ?.querySelector('legend')?.innerText || '';
                  return {
                    tag: element.tagName.toLowerCase(),
                    id,
                    name: element.getAttribute('name') || '',
                    type: (element.getAttribute('type') || '').toLowerCase(),
                    role: (element.getAttribute('role') || '').toLowerCase(),
                    required: element.required || element.getAttribute('aria-required') === 'true',
                    autocomplete: element.getAttribute('autocomplete') || '',
                    label: label.trim().replace(/\s+/g, ' '),
                    groupLabel: legend.trim().replace(/\s+/g, ' '),
                    checked: typeof element.checked === 'boolean' ? element.checked : null,
                    visible: !!(
                      element.offsetWidth || element.offsetHeight ||
                      element.getClientRects().length
                    )
                  };
                }
                """
            )
            input_type = self._input_type(metadata)
            if not metadata["visible"] and input_type not in {"file", "password"}:
                continue
            options: tuple[str, ...] = ()
            options_complete = True
            if input_type == "select":
                options = tuple(
                    text.strip()
                    for text in locator.locator("option").all_text_contents()
                    if text.strip()
                )
                options_complete = bool(options)
            elif input_type == "combobox":
                options, options_complete = self._inspect_combobox_options(locator)
            scanned.append(
                {
                    "index": index,
                    "locator": locator,
                    "field_id": metadata["id"],
                    "name": metadata["name"],
                    "label": metadata["label"],
                    "group_label": metadata["groupLabel"],
                    "autocomplete": metadata["autocomplete"],
                    "input_type": input_type,
                    "required": bool(metadata["required"]),
                    "checked": metadata["checked"],
                    "options": options,
                    "options_complete": options_complete,
                }
            )
        return scanned

    def _inspect_combobox_options(self, locator: Any) -> tuple[tuple[str, ...], bool]:
        try:
            locator.click()
            option_locator = self._page.locator('[role="option"]:visible')
            options: list[str] = []
            reached_end = False
            for _ in range(100):
                for text in option_locator.all_text_contents():
                    normalized = text.strip()
                    if normalized and normalized not in options:
                        options.append(normalized)
                if option_locator.count() == 0:
                    break
                scroll = option_locator.first.evaluate(
                    r"""
                    option => {
                      let container = option.parentElement;
                      while (container) {
                        if (container.scrollHeight > container.clientHeight + 1) {
                          const before = container.scrollTop;
                          const maximum = container.scrollHeight - container.clientHeight;
                          container.scrollTop = Math.min(maximum, before + container.clientHeight);
                          return {before, after: container.scrollTop, maximum};
                        }
                        container = container.parentElement;
                      }
                      return {before: 0, after: 0, maximum: 0};
                    }
                    """
                )
                if scroll["maximum"] == 0:
                    reached_end = True
                    break
                if scroll["after"] >= scroll["maximum"]:
                    self._page.wait_for_timeout(50)
                    for text in option_locator.all_text_contents():
                        normalized = text.strip()
                        if normalized and normalized not in options:
                            options.append(normalized)
                    reached_end = True
                    break
                if scroll["after"] == scroll["before"]:
                    break
                self._page.wait_for_timeout(50)
            self._page.keyboard.press("Escape")
            return tuple(options), bool(options) and reached_end
        except Exception:
            try:
                self._page.keyboard.press("Escape")
            except Exception:
                pass
            return (), False

    def _origin(self) -> str:
        parsed = urlparse(self.url)
        return f"{parsed.scheme}://{parsed.netloc}"

    def _workday_stage(self) -> WorkdayStage:
        try:
            headings = self._page.locator("main h2, main h3").all_text_contents()
        except Exception:
            return WorkdayStage.UNKNOWN
        for heading in reversed(headings):
            stage = WorkdayAdapter.classify_stage(str(heading))
            if stage is not WorkdayStage.UNKNOWN:
                return stage
        return WorkdayStage.UNKNOWN

    def _unique_id(self, candidate: str) -> str:
        normalized = re.sub(r"[^a-zA-Z0-9_.-]+", "_", candidate).strip("_") or "field"
        result = normalized
        counter = 2
        while result in self._field_refs:
            result = f"{normalized}_{counter}"
            counter += 1
        return result

    @staticmethod
    def _input_type(metadata: dict[str, Any]) -> str:
        if metadata["tag"] == "textarea":
            return "textarea"
        if metadata["tag"] == "select":
            return "select"
        if metadata["role"] == "combobox":
            return "combobox"
        if metadata["tag"] == "button" or metadata["type"] in {"submit", "button"}:
            return "button"
        return metadata["type"] or "text"

    @staticmethod
    def _semantic(label: str, name: str, autocomplete: str, input_type: str) -> str:
        haystack = " ".join((label, name, autocomplete)).casefold()
        normalized_label = " ".join(label.casefold().split())
        if input_type == "password":
            return "credential"
        if "one-time-code" in autocomplete or any(
            marker in haystack for marker in ("verification code", "code de vérification", "otp")
        ):
            return "verification_code"
        if "email" in haystack and any(marker in haystack for marker in ("confirm", "verify")):
            return "email_confirmation"
        if "email" in haystack:
            return "email"
        if any(marker in haystack for marker in ("resume", "curriculum", "cv")):
            return "resume"
        if any(marker in haystack for marker in ("job alert", "talent community", "marketing")):
            return "marketing_opt_in"
        if any(marker in haystack for marker in ("privacy", "terms", "data consent")):
            return "required_consent"
        if input_type == "button":
            if normalized_label in {
                "submit",
                "submit application",
                "send application",
                "apply",
                "postuler",
            }:
                return "final_submit"
            if normalized_label in {"next", "save and continue", "continue"}:
                return "stage_continue"
        return ""

    @staticmethod
    def _as_sequence(value: object) -> tuple[object, ...]:
        if isinstance(value, (list, tuple)):
            return tuple(value)
        raise AdapterError("checkbox group answer must be a list")

    @staticmethod
    def _select_one(reference: _FieldReference, value: str) -> None:
        locator = (reference.option_locators or {}).get(value)
        if locator is None:
            raise AdapterError(f"radio option was not inspected: {value}")
        locator.check()

    @staticmethod
    def _checked_options(reference: _FieldReference) -> list[str]:
        return [
            option
            for option, locator in (reference.option_locators or {}).items()
            if locator.is_checked()
        ]


class PlaywrightTab:
    def __init__(self, page: Any) -> None:
        self.page = page

    @property
    def url(self) -> str:
        return str(self.page.url)

    @property
    def closed(self) -> bool:
        return bool(self.page.is_closed())

    def close(self) -> None:
        self.page.close()


class PlaywrightRuntime:
    def __init__(
        self,
        manager: Any,
        context: Any,
        *,
        browser: Any = None,
        seleniumbase_session: Any = None,
    ) -> None:
        self._manager = manager
        self.context = context
        self._browser = browser
        self._seleniumbase_session = seleniumbase_session

    @classmethod
    def launch(
        cls,
        *,
        user_data_dir: str | Path,
        headless: bool = True,
        timeout_ms: int = 30000,
        runtime_engine: str = "playwright",
    ) -> PlaywrightRuntime:
        try:
            from playwright.sync_api import sync_playwright
        except ImportError as exc:
            raise PlaywrightUnavailableError(
                "install the browser extra and Chromium: pip install -e '.[browser]' && "
                "python -m playwright install chromium"
            ) from exc
        profile = Path(user_data_dir)
        profile.mkdir(parents=True, exist_ok=True)
        manager = sync_playwright().start()
        browser = None
        seleniumbase_session = None
        try:
            if runtime_engine == "seleniumbase_playwright":
                try:
                    from seleniumbase import sb_cdp
                except ImportError as exc:
                    raise PlaywrightUnavailableError(
                        "install the Phase 5 browser extra: pip install -e '.[browser]'"
                    ) from exc
                seleniumbase_session = sb_cdp.Chrome(
                    user_data_dir=str(profile),
                    headless=headless,
                    headed=not headless,
                    incognito=False,
                    guest=False,
                )
                browser = manager.chromium.connect_over_cdp(
                    seleniumbase_session.get_endpoint_url()
                )
                if not browser.contexts:
                    browser.close()
                    seleniumbase_session.quit()
                    raise PlaywrightUnavailableError(
                        "SeleniumBase browser exposed no Playwright context"
                    )
                context = browser.contexts[0]
                context.set_default_timeout(timeout_ms)
                return cls(
                    manager,
                    context,
                    browser=browser,
                    seleniumbase_session=seleniumbase_session,
                )
            if runtime_engine != "playwright":
                raise PlaywrightUnavailableError(
                    f"unsupported browser runtime engine: {runtime_engine}"
                )
            context = manager.chromium.launch_persistent_context(
                user_data_dir=str(profile),
                headless=headless,
                accept_downloads=False,
            )
            context.set_default_timeout(timeout_ms)
            return cls(manager, context)
        except Exception:
            try:
                if browser is not None:
                    browser.close()
            finally:
                try:
                    if seleniumbase_session is not None:
                        seleniumbase_session.quit()
                finally:
                    manager.stop()
            raise

    def active_page(self) -> PlaywrightPagePort:
        return PlaywrightPagePort(self.active_native_page())

    def active_native_page(self) -> Any:
        return self.context.pages[-1] if self.context.pages else self.context.new_page()

    def close_completed_tabs(
        self,
        *,
        completed_url_prefixes: tuple[str, ...],
        keep_urls: tuple[str, ...] = (),
    ) -> tuple[str, ...]:
        return close_completed_tabs(
            (PlaywrightTab(page) for page in self.context.pages),
            completed_url_prefixes=completed_url_prefixes,
            keep_urls=keep_urls,
        )

    def close(self) -> None:
        try:
            if self._browser is not None:
                self._browser.close()
            else:
                self.context.close()
        finally:
            try:
                if self._seleniumbase_session is not None:
                    self._seleniumbase_session.quit()
            finally:
                self._manager.stop()
