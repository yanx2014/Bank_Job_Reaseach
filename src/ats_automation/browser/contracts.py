from __future__ import annotations

from typing import Protocol

from ..adapters.base import FormSnapshot


class BrowserPagePort(Protocol):
    @property
    def url(self) -> str: ...

    def navigate(self, url: str) -> None: ...

    def inventory(
        self,
        *,
        platform: str,
        application_language: str,
        cv_path: str,
        candidate_email: str,
    ) -> FormSnapshot: ...

    def challenge_category(self) -> str | None: ...

    def fill_field(self, field_id: str, value: object) -> None: ...

    def read_field(self, field_id: str) -> object: ...

    def advance_workflow_stage(self) -> None: ...

    def page_text(self) -> str: ...

    def close(self) -> None: ...


class BrowserTabPort(Protocol):
    @property
    def url(self) -> str: ...

    @property
    def closed(self) -> bool: ...

    def close(self) -> None: ...

