from __future__ import annotations

import json
import sqlite3
from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from .enums import (
    AccountState,
    ApplicationState,
    ApprovalStatus,
    AuthAction,
    CampaignAction,
    CampaignAuthorizationStatus,
    EventType,
    VerificationState,
)
from .models import (
    AccountMetadata,
    AuthActionApproval,
    BrowserCheckpoint,
    CampaignAuthorization,
    FieldPattern,
    JobOffer,
    JobRecord,
    SubmissionApproval,
    VerificationCheckpoint,
)
from .security import assert_no_secrets


SCHEMA_VERSION = 4


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")


class DatabaseError(RuntimeError):
    pass


class WorkflowDatabase:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self) -> None:
        with self.connection() as connection:
            connection.executescript(
                """
                CREATE TABLE IF NOT EXISTS schema_metadata (
                    schema_version INTEGER NOT NULL,
                    applied_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS jobs (
                    job_key TEXT PRIMARY KEY,
                    source TEXT NOT NULL,
                    source_job_id TEXT NOT NULL DEFAULT '',
                    source_url TEXT NOT NULL DEFAULT '',
                    employer TEXT NOT NULL,
                    title TEXT NOT NULL,
                    country TEXT NOT NULL,
                    application_url TEXT NOT NULL DEFAULT '',
                    ats_platform TEXT NOT NULL DEFAULT 'unknown',
                    language TEXT NOT NULL DEFAULT 'unknown',
                    state TEXT NOT NULL,
                    metadata_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS application_events (
                    event_id TEXT PRIMARY KEY,
                    job_key TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    from_state TEXT,
                    to_state TEXT,
                    payload_json TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(job_key) REFERENCES jobs(job_key)
                );

                CREATE INDEX IF NOT EXISTS idx_application_events_job_time
                    ON application_events(job_key, created_at);

                CREATE TABLE IF NOT EXISTS approvals (
                    approval_id TEXT PRIMARY KEY,
                    job_key TEXT NOT NULL,
                    action TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    approved_at TEXT,
                    expires_at TEXT NOT NULL,
                    consumed_at TEXT,
                    FOREIGN KEY(job_key) REFERENCES jobs(job_key)
                );

                CREATE INDEX IF NOT EXISTS idx_approvals_job_status
                    ON approvals(job_key, status);

                CREATE TABLE IF NOT EXISTS ats_accounts (
                    account_key TEXT PRIMARY KEY,
                    ats_platform TEXT NOT NULL,
                    exact_origin TEXT NOT NULL,
                    employer TEXT NOT NULL,
                    account_identifier_hint TEXT NOT NULL,
                    credential_alias TEXT NOT NULL,
                    state TEXT NOT NULL,
                    verification_channel TEXT NOT NULL,
                    notes TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL,
                    UNIQUE(exact_origin, account_identifier_hint)
                );

                CREATE TABLE IF NOT EXISTS field_patterns (
                    fingerprint TEXT PRIMARY KEY,
                    ats_platform TEXT NOT NULL,
                    employer_domain TEXT NOT NULL,
                    normalized_label TEXT NOT NULL,
                    input_type TEXT NOT NULL,
                    options_hash TEXT NOT NULL DEFAULT '',
                    answer_key TEXT NOT NULL,
                    evidence_reference TEXT NOT NULL DEFAULT '',
                    success_count INTEGER NOT NULL DEFAULT 0,
                    failure_count INTEGER NOT NULL DEFAULT 0,
                    confidence REAL NOT NULL DEFAULT 0.0,
                    last_seen_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS browser_checkpoints (
                    job_key TEXT PRIMARY KEY,
                    adapter TEXT NOT NULL,
                    origin TEXT NOT NULL,
                    page_url TEXT NOT NULL,
                    phase TEXT NOT NULL,
                    form_fingerprint TEXT NOT NULL,
                    completed_fields_json TEXT NOT NULL DEFAULT '[]',
                    answer_fingerprints_json TEXT NOT NULL DEFAULT '{}',
                    state TEXT NOT NULL,
                    last_error_category TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(job_key) REFERENCES jobs(job_key)
                );

                CREATE TABLE IF NOT EXISTS auth_action_approvals (
                    approval_id TEXT PRIMARY KEY,
                    job_key TEXT NOT NULL,
                    account_key TEXT NOT NULL,
                    exact_origin TEXT NOT NULL,
                    action TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    approved_at TEXT,
                    expires_at TEXT NOT NULL,
                    consumed_at TEXT,
                    FOREIGN KEY(job_key) REFERENCES jobs(job_key),
                    FOREIGN KEY(account_key) REFERENCES ats_accounts(account_key)
                );

                CREATE INDEX IF NOT EXISTS idx_auth_approvals_job_status
                    ON auth_action_approvals(job_key, status);

                CREATE TABLE IF NOT EXISTS verification_checkpoints (
                    request_id TEXT PRIMARY KEY,
                    job_key TEXT NOT NULL,
                    account_key TEXT NOT NULL,
                    exact_origin TEXT NOT NULL,
                    sender_domain TEXT NOT NULL,
                    reference_hash TEXT NOT NULL,
                    requested_after TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    state TEXT NOT NULL,
                    evidence_hash TEXT NOT NULL DEFAULT '',
                    updated_at TEXT NOT NULL,
                    FOREIGN KEY(job_key) REFERENCES jobs(job_key),
                    FOREIGN KEY(account_key) REFERENCES ats_accounts(account_key)
                );

                CREATE TABLE IF NOT EXISTS campaign_authorizations (
                    authorization_id TEXT PRIMARY KEY,
                    label TEXT NOT NULL,
                    status TEXT NOT NULL,
                    allowed_actions_json TEXT NOT NULL,
                    allowed_countries_json TEXT NOT NULL,
                    allowed_platforms_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    approved_at TEXT,
                    revoked_at TEXT
                );

                CREATE TABLE IF NOT EXISTS delegated_action_approvals (
                    approval_id TEXT PRIMARY KEY,
                    authorization_id TEXT NOT NULL,
                    job_key TEXT NOT NULL,
                    account_key TEXT NOT NULL DEFAULT '',
                    exact_origin TEXT NOT NULL,
                    action TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY(authorization_id)
                        REFERENCES campaign_authorizations(authorization_id),
                    FOREIGN KEY(job_key) REFERENCES jobs(job_key)
                );

                CREATE INDEX IF NOT EXISTS idx_campaign_authorizations_status
                    ON campaign_authorizations(status, expires_at);

                CREATE INDEX IF NOT EXISTS idx_delegated_approvals_authorization
                    ON delegated_action_approvals(authorization_id, created_at);
                """
            )
            row = connection.execute(
                "SELECT MAX(schema_version) AS version FROM schema_metadata"
            ).fetchone()
            current = row["version"] if row else None
            if current is None:
                connection.execute(
                    "INSERT INTO schema_metadata(schema_version, applied_at) VALUES (?, ?)",
                    (SCHEMA_VERSION, utc_now()),
                )
            elif current in {1, 2, 3}:
                connection.execute(
                    "INSERT INTO schema_metadata(schema_version, applied_at) VALUES (?, ?)",
                    (SCHEMA_VERSION, utc_now()),
                )
            elif current != SCHEMA_VERSION:
                raise DatabaseError(
                    f"unsupported database schema {current}; expected {SCHEMA_VERSION}"
                )

    def insert_job(
        self,
        job_key: str,
        offer: JobOffer,
        *,
        initial_state: ApplicationState = ApplicationState.DISCOVERED,
        event_type: EventType = EventType.JOB_REGISTERED,
        event_payload: Mapping[str, Any] | None = None,
    ) -> bool:
        assert_no_secrets(offer.metadata)
        payload = dict(event_payload or {})
        assert_no_secrets(payload)
        now = utc_now()
        with self.connection() as connection:
            cursor = connection.execute(
                """
                INSERT OR IGNORE INTO jobs(
                    job_key, source, source_job_id, source_url, employer, title, country,
                    application_url, ats_platform, language, state, metadata_json,
                    created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job_key,
                    offer.source,
                    offer.source_job_id,
                    offer.source_url,
                    offer.employer,
                    offer.title,
                    offer.country,
                    offer.application_url,
                    offer.ats_platform,
                    offer.language,
                    initial_state.value,
                    json.dumps(offer.metadata, ensure_ascii=False, sort_keys=True),
                    now,
                    now,
                ),
            )
            if cursor.rowcount == 0:
                return False
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=event_type,
                from_state=None,
                to_state=initial_state,
                payload=payload,
            )
            return True

    def get_job(self, job_key: str) -> JobRecord | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM jobs WHERE job_key = ?", (job_key,)
            ).fetchone()
        return self._job_from_row(row) if row else None

    def list_jobs(self, state: ApplicationState | None = None) -> list[JobRecord]:
        query = "SELECT * FROM jobs"
        parameters: tuple[str, ...] = ()
        if state is not None:
            query += " WHERE state = ?"
            parameters = (state.value,)
        query += " ORDER BY updated_at DESC, job_key"
        with self.connection() as connection:
            rows = connection.execute(query, parameters).fetchall()
        return [self._job_from_row(row) for row in rows]

    def transition_job(
        self,
        job_key: str,
        expected_state: ApplicationState,
        target_state: ApplicationState,
        *,
        event_type: EventType = EventType.STATE_TRANSITIONED,
        payload: Mapping[str, Any] | None = None,
    ) -> None:
        event_payload = dict(payload or {})
        assert_no_secrets(event_payload)
        now = utc_now()
        with self.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE jobs SET state = ?, updated_at = ?
                WHERE job_key = ? AND state = ?
                """,
                (target_state.value, now, job_key, expected_state.value),
            )
            if cursor.rowcount != 1:
                row = connection.execute(
                    "SELECT state FROM jobs WHERE job_key = ?", (job_key,)
                ).fetchone()
                actual = row["state"] if row else "missing"
                raise DatabaseError(
                    f"state changed concurrently for {job_key}: "
                    f"expected {expected_state.value}, found {actual}"
                )
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=event_type,
                from_state=expected_state,
                to_state=target_state,
                payload=event_payload,
            )

    def create_approval(self, job_key: str, expires_at: str) -> str:
        approval_id = str(uuid4())
        now = utc_now()
        with self.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE jobs SET state = ?, updated_at = ?
                WHERE job_key = ? AND state = ?
                """,
                (
                    ApplicationState.APPROVAL_PENDING.value,
                    now,
                    job_key,
                    ApplicationState.PREPARED.value,
                ),
            )
            if cursor.rowcount != 1:
                raise DatabaseError("job must be prepared before requesting approval")
            connection.execute(
                """
                INSERT INTO approvals(
                    approval_id, job_key, action, status, created_at, expires_at
                ) VALUES (?, ?, 'submit_application', ?, ?, ?)
                """,
                (approval_id, job_key, ApprovalStatus.PENDING.value, now, expires_at),
            )
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=EventType.STATE_TRANSITIONED,
                from_state=ApplicationState.PREPARED,
                to_state=ApplicationState.APPROVAL_PENDING,
                payload={"reason": "submission approval requested"},
            )
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=EventType.APPROVAL_REQUESTED,
                from_state=ApplicationState.PREPARED,
                to_state=ApplicationState.APPROVAL_PENDING,
                payload={"approval_id": approval_id, "expires_at": expires_at},
            )
        return approval_id

    def approve(self, approval_id: str) -> None:
        now = utc_now()
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
            if row is None:
                raise DatabaseError(f"approval not found: {approval_id}")
            if row["status"] != ApprovalStatus.PENDING.value:
                raise DatabaseError(f"approval is not pending: {approval_id}")
            if row["expires_at"] <= now:
                connection.execute(
                    "UPDATE approvals SET status = ? WHERE approval_id = ?",
                    (ApprovalStatus.EXPIRED.value, approval_id),
                )
                raise DatabaseError(f"approval expired: {approval_id}")
            connection.execute(
                "UPDATE approvals SET status = ?, approved_at = ? WHERE approval_id = ?",
                (ApprovalStatus.APPROVED.value, now, approval_id),
            )
            self._insert_event(
                connection,
                job_key=row["job_key"],
                event_type=EventType.APPROVAL_GRANTED,
                from_state=ApplicationState.APPROVAL_PENDING,
                to_state=ApplicationState.APPROVAL_PENDING,
                payload={"approval_id": approval_id},
            )

    def get_submission_approval(self, approval_id: str) -> SubmissionApproval | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
            ).fetchone()
        if row is None:
            return None
        return SubmissionApproval(
            approval_id=row["approval_id"],
            job_key=row["job_key"],
            action=row["action"],
            status=ApprovalStatus(row["status"]),
            created_at=row["created_at"],
            expires_at=row["expires_at"],
            approved_at=row["approved_at"] or "",
            consumed_at=row["consumed_at"] or "",
        )

    def consume_approval(self, approval_id: str, job_key: str) -> None:
        now = utc_now()
        with self.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE approvals SET status = ?, consumed_at = ?
                WHERE approval_id = ? AND job_key = ? AND action = 'submit_application'
                  AND status = ? AND expires_at > ?
                """,
                (
                    ApprovalStatus.CONSUMED.value,
                    now,
                    approval_id,
                    job_key,
                    ApprovalStatus.APPROVED.value,
                    now,
                ),
            )
            if cursor.rowcount != 1:
                raise DatabaseError(
                    "approval is missing, expired, already used, or for another job"
                )
            state_cursor = connection.execute(
                """
                UPDATE jobs SET state = ?, updated_at = ?
                WHERE job_key = ? AND state = ?
                """,
                (
                    ApplicationState.SUBMITTING.value,
                    now,
                    job_key,
                    ApplicationState.APPROVAL_PENDING.value,
                ),
            )
            if state_cursor.rowcount != 1:
                raise DatabaseError("job is not awaiting submission approval")
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=EventType.APPROVAL_CONSUMED,
                from_state=ApplicationState.APPROVAL_PENDING,
                to_state=ApplicationState.SUBMITTING,
                payload={"approval_id": approval_id},
            )
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=EventType.STATE_TRANSITIONED,
                from_state=ApplicationState.APPROVAL_PENDING,
                to_state=ApplicationState.SUBMITTING,
                payload={"approval_id": approval_id, "reason": "one-use approval consumed"},
            )

    def upsert_account(self, account_key: str, metadata: AccountMetadata) -> None:
        payload = {
            "account_key": account_key,
            "ats_platform": metadata.ats_platform,
            "exact_origin": metadata.exact_origin,
            "employer": metadata.employer,
            "account_identifier_hint": metadata.account_identifier_hint,
            "credential_alias": metadata.credential_alias,
            "state": metadata.state.value,
            "verification_channel": metadata.verification_channel,
            "notes": metadata.notes,
        }
        assert_no_secrets(payload)
        with self.connection() as connection:
            connection.execute(
                """
                INSERT INTO ats_accounts(
                    account_key, ats_platform, exact_origin, employer,
                    account_identifier_hint, credential_alias, state,
                    verification_channel, notes, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(account_key) DO UPDATE SET
                    ats_platform = excluded.ats_platform,
                    exact_origin = excluded.exact_origin,
                    employer = excluded.employer,
                    account_identifier_hint = excluded.account_identifier_hint,
                    credential_alias = excluded.credential_alias,
                    state = excluded.state,
                    verification_channel = excluded.verification_channel,
                    notes = excluded.notes,
                    updated_at = excluded.updated_at
                """,
                (*payload.values(), utc_now()),
            )

    def get_account(self, account_key: str) -> AccountMetadata | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM ats_accounts WHERE account_key = ?", (account_key,)
            ).fetchone()
        if row is None:
            return None
        return AccountMetadata(
            ats_platform=row["ats_platform"],
            exact_origin=row["exact_origin"],
            employer=row["employer"],
            account_identifier_hint=row["account_identifier_hint"],
            credential_alias=row["credential_alias"],
            state=AccountState(row["state"]),
            verification_channel=row["verification_channel"],
            notes=row["notes"],
        )

    def update_account_state(self, account_key: str, state: AccountState) -> None:
        with self.connection() as connection:
            cursor = connection.execute(
                "UPDATE ats_accounts SET state = ?, updated_at = ? WHERE account_key = ?",
                (state.value, utc_now(), account_key),
            )
        if cursor.rowcount != 1:
            raise DatabaseError(f"account not found: {account_key}")

    def create_auth_action_approval(
        self,
        *,
        job_key: str,
        account_key: str,
        exact_origin: str,
        action: AuthAction,
        expires_at: str,
    ) -> str:
        approval_id = str(uuid4())
        payload = {
            "approval_id": approval_id,
            "account_key": account_key,
            "exact_origin": exact_origin,
            "action": action.value,
            "expires_at": expires_at,
        }
        assert_no_secrets(payload)
        with self.connection() as connection:
            job = connection.execute(
                "SELECT state FROM jobs WHERE job_key = ?", (job_key,)
            ).fetchone()
            account = connection.execute(
                "SELECT exact_origin FROM ats_accounts WHERE account_key = ?",
                (account_key,),
            ).fetchone()
            if job is None:
                raise DatabaseError(f"job not found: {job_key}")
            if account is None:
                raise DatabaseError(f"account not found: {account_key}")
            if account["exact_origin"] != exact_origin:
                raise DatabaseError("auth approval origin does not match account origin")
            now = utc_now()
            connection.execute(
                """
                INSERT INTO auth_action_approvals(
                    approval_id, job_key, account_key, exact_origin, action,
                    status, created_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    approval_id,
                    job_key,
                    account_key,
                    exact_origin,
                    action.value,
                    ApprovalStatus.PENDING.value,
                    now,
                    expires_at,
                ),
            )
            pending_account_state = (
                AccountState.ACCOUNT_CREATION_PENDING
                if action is AuthAction.CREATE_ACCOUNT
                else AccountState.RESET_REQUESTED
            )
            connection.execute(
                "UPDATE ats_accounts SET state = ?, updated_at = ? WHERE account_key = ?",
                (pending_account_state.value, now, account_key),
            )
            current = ApplicationState(job["state"])
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=EventType.AUTH_ACTION_REQUESTED,
                from_state=current,
                to_state=current,
                payload=payload,
            )
        return approval_id

    def approve_auth_action(self, approval_id: str) -> None:
        now = utc_now()
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM auth_action_approvals WHERE approval_id = ?",
                (approval_id,),
            ).fetchone()
            if row is None:
                raise DatabaseError(f"auth approval not found: {approval_id}")
            if row["status"] != ApprovalStatus.PENDING.value:
                raise DatabaseError(f"auth approval is not pending: {approval_id}")
            if row["expires_at"] <= now:
                connection.execute(
                    "UPDATE auth_action_approvals SET status = ? WHERE approval_id = ?",
                    (ApprovalStatus.EXPIRED.value, approval_id),
                )
                raise DatabaseError(f"auth approval expired: {approval_id}")
            connection.execute(
                """
                UPDATE auth_action_approvals
                SET status = ?, approved_at = ?
                WHERE approval_id = ?
                """,
                (ApprovalStatus.APPROVED.value, now, approval_id),
            )
            current = self._job_state(connection, row["job_key"])
            self._insert_event(
                connection,
                job_key=row["job_key"],
                event_type=EventType.AUTH_ACTION_APPROVED,
                from_state=current,
                to_state=current,
                payload={
                    "approval_id": approval_id,
                    "account_key": row["account_key"],
                    "action": row["action"],
                },
            )

    def consume_auth_action(
        self,
        *,
        approval_id: str,
        job_key: str,
        account_key: str,
        exact_origin: str,
        action: AuthAction,
    ) -> None:
        now = utc_now()
        with self.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE auth_action_approvals SET status = ?, consumed_at = ?
                WHERE approval_id = ? AND job_key = ? AND account_key = ?
                  AND exact_origin = ? AND action = ? AND status = ?
                  AND expires_at > ?
                """,
                (
                    ApprovalStatus.CONSUMED.value,
                    now,
                    approval_id,
                    job_key,
                    account_key,
                    exact_origin,
                    action.value,
                    ApprovalStatus.APPROVED.value,
                    now,
                ),
            )
            if cursor.rowcount != 1:
                raise DatabaseError(
                    "auth approval is missing, expired, already used, or mismatched"
                )
            connection.execute(
                "UPDATE ats_accounts SET state = ?, updated_at = ? WHERE account_key = ?",
                (AccountState.SECURE_HANDOFF.value, now, account_key),
            )
            current = self._job_state(connection, job_key)
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=EventType.AUTH_ACTION_CONSUMED,
                from_state=current,
                to_state=current,
                payload={
                    "approval_id": approval_id,
                    "account_key": account_key,
                    "action": action.value,
                    "exact_origin": exact_origin,
                },
            )

    def get_auth_action_approval(self, approval_id: str) -> AuthActionApproval | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM auth_action_approvals WHERE approval_id = ?",
                (approval_id,),
            ).fetchone()
        if row is None:
            return None
        return AuthActionApproval(
            approval_id=row["approval_id"],
            job_key=row["job_key"],
            account_key=row["account_key"],
            exact_origin=row["exact_origin"],
            action=AuthAction(row["action"]),
            status=row["status"],
            created_at=row["created_at"],
            expires_at=row["expires_at"],
            approved_at=row["approved_at"] or "",
            consumed_at=row["consumed_at"] or "",
        )

    def create_campaign_authorization(
        self,
        *,
        label: str,
        allowed_actions: tuple[CampaignAction, ...],
        allowed_countries: tuple[str, ...],
        allowed_platforms: tuple[str, ...],
        expires_at: str,
    ) -> str:
        authorization_id = str(uuid4())
        payload = {
            "label": label,
            "allowed_actions": [action.value for action in allowed_actions],
            "allowed_countries": list(allowed_countries),
            "allowed_platforms": list(allowed_platforms),
        }
        assert_no_secrets(payload)
        with self.connection() as connection:
            connection.execute(
                """
                INSERT INTO campaign_authorizations(
                    authorization_id, label, status, allowed_actions_json,
                    allowed_countries_json, allowed_platforms_json,
                    created_at, expires_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    authorization_id,
                    label,
                    CampaignAuthorizationStatus.PENDING.value,
                    json.dumps(payload["allowed_actions"], sort_keys=True),
                    json.dumps(payload["allowed_countries"], sort_keys=True),
                    json.dumps(payload["allowed_platforms"], sort_keys=True),
                    utc_now(),
                    expires_at,
                ),
            )
        return authorization_id

    def approve_campaign_authorization(self, authorization_id: str) -> None:
        now = utc_now()
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM campaign_authorizations WHERE authorization_id = ?",
                (authorization_id,),
            ).fetchone()
            if row is None:
                raise DatabaseError(f"campaign authorization not found: {authorization_id}")
            if row["status"] != CampaignAuthorizationStatus.PENDING.value:
                raise DatabaseError("campaign authorization is not pending")
            if row["expires_at"] <= now:
                connection.execute(
                    "UPDATE campaign_authorizations SET status = ? WHERE authorization_id = ?",
                    (CampaignAuthorizationStatus.EXPIRED.value, authorization_id),
                )
                raise DatabaseError("campaign authorization expired before approval")
            connection.execute(
                """
                UPDATE campaign_authorizations
                SET status = ?, approved_at = ?
                WHERE authorization_id = ?
                """,
                (
                    CampaignAuthorizationStatus.ACTIVE.value,
                    now,
                    authorization_id,
                ),
            )

    def revoke_campaign_authorization(self, authorization_id: str) -> None:
        now = utc_now()
        with self.connection() as connection:
            cursor = connection.execute(
                """
                UPDATE campaign_authorizations
                SET status = ?, revoked_at = ?
                WHERE authorization_id = ? AND status IN (?, ?)
                """,
                (
                    CampaignAuthorizationStatus.REVOKED.value,
                    now,
                    authorization_id,
                    CampaignAuthorizationStatus.PENDING.value,
                    CampaignAuthorizationStatus.ACTIVE.value,
                ),
            )
            if cursor.rowcount != 1:
                raise DatabaseError("campaign authorization cannot be revoked")

    def get_campaign_authorization(
        self, authorization_id: str
    ) -> CampaignAuthorization | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM campaign_authorizations WHERE authorization_id = ?",
                (authorization_id,),
            ).fetchone()
        if row is None:
            return None
        return CampaignAuthorization(
            authorization_id=row["authorization_id"],
            label=row["label"],
            status=CampaignAuthorizationStatus(row["status"]),
            allowed_actions=tuple(
                CampaignAction(value) for value in json.loads(row["allowed_actions_json"])
            ),
            allowed_countries=tuple(json.loads(row["allowed_countries_json"])),
            allowed_platforms=tuple(json.loads(row["allowed_platforms_json"])),
            created_at=row["created_at"],
            expires_at=row["expires_at"],
            approved_at=row["approved_at"] or "",
            revoked_at=row["revoked_at"] or "",
        )

    def record_delegated_approval(
        self,
        *,
        approval_id: str,
        authorization_id: str,
        job_key: str,
        account_key: str,
        exact_origin: str,
        action: CampaignAction,
    ) -> None:
        payload = {
            "approval_id": approval_id,
            "authorization_id": authorization_id,
            "account_key": account_key,
            "exact_origin": exact_origin,
            "action": action.value,
        }
        assert_no_secrets(payload)
        with self.connection() as connection:
            connection.execute(
                """
                INSERT INTO delegated_action_approvals(
                    approval_id, authorization_id, job_key, account_key,
                    exact_origin, action, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    approval_id,
                    authorization_id,
                    job_key,
                    account_key,
                    exact_origin,
                    action.value,
                    utc_now(),
                ),
            )
            current = self._job_state(connection, job_key)
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=EventType.CAMPAIGN_ACTION_DELEGATED,
                from_state=current,
                to_state=current,
                payload=payload,
            )

    def delegated_approval_authorization(self, approval_id: str) -> str | None:
        with self.connection() as connection:
            row = connection.execute(
                """
                SELECT authorization_id FROM delegated_action_approvals
                WHERE approval_id = ?
                """,
                (approval_id,),
            ).fetchone()
        return row["authorization_id"] if row else None

    def save_verification_checkpoint(
        self,
        *,
        request_id: str,
        job_key: str,
        account_key: str,
        exact_origin: str,
        sender_domain: str,
        reference_hash: str,
        requested_after: str,
        expires_at: str,
        state: VerificationState,
        evidence_hash: str = "",
    ) -> None:
        payload = {
            "request_id": request_id,
            "account_key": account_key,
            "exact_origin": exact_origin,
            "sender_domain": sender_domain,
            "reference_hash": reference_hash,
            "requested_after": requested_after,
            "expires_at": expires_at,
            "state": state.value,
            "evidence_hash": evidence_hash,
        }
        assert_no_secrets(payload)
        with self.connection() as connection:
            current = self._job_state(connection, job_key)
            connection.execute(
                """
                INSERT INTO verification_checkpoints(
                    request_id, job_key, account_key, exact_origin, sender_domain,
                    reference_hash, requested_after, expires_at, state,
                    evidence_hash, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(request_id) DO UPDATE SET
                    state = excluded.state,
                    evidence_hash = excluded.evidence_hash,
                    updated_at = excluded.updated_at
                """,
                (
                    request_id,
                    job_key,
                    account_key,
                    exact_origin,
                    sender_domain,
                    reference_hash,
                    requested_after,
                    expires_at,
                    state.value,
                    evidence_hash,
                    utc_now(),
                ),
            )
            event_type = (
                EventType.VERIFICATION_COMPLETED
                if state is VerificationState.COMPLETED
                else EventType.VERIFICATION_PAUSED
                if state
                in {VerificationState.AMBIGUOUS, VerificationState.USER_ACTION_REQUIRED}
                else EventType.VERIFICATION_REQUESTED
            )
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=event_type,
                from_state=current,
                to_state=current,
                payload=payload,
            )

    def get_verification_checkpoint(
        self, request_id: str
    ) -> VerificationCheckpoint | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM verification_checkpoints WHERE request_id = ?",
                (request_id,),
            ).fetchone()
        if row is None:
            return None
        return VerificationCheckpoint(
            request_id=row["request_id"],
            job_key=row["job_key"],
            account_key=row["account_key"],
            exact_origin=row["exact_origin"],
            sender_domain=row["sender_domain"],
            reference_hash=row["reference_hash"],
            requested_after=row["requested_after"],
            expires_at=row["expires_at"],
            state=VerificationState(row["state"]),
            evidence_hash=row["evidence_hash"],
            updated_at=row["updated_at"],
        )

    def observe_pattern(self, fingerprint: str, pattern: FieldPattern, succeeded: bool) -> None:
        payload = {
            "fingerprint": fingerprint,
            "ats_platform": pattern.ats_platform,
            "employer_domain": pattern.employer_domain,
            "normalized_label": pattern.normalized_label,
            "input_type": pattern.input_type,
            "options_hash": pattern.options_hash,
            "answer_key": pattern.answer_key,
            "evidence_reference": pattern.evidence_reference,
        }
        assert_no_secrets(payload)
        success_increment = 1 if succeeded else 0
        failure_increment = 0 if succeeded else 1
        with self.connection() as connection:
            connection.execute(
                """
                INSERT INTO field_patterns(
                    fingerprint, ats_platform, employer_domain, normalized_label,
                    input_type, options_hash, answer_key, evidence_reference,
                    success_count, failure_count, confidence, last_seen_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(fingerprint) DO UPDATE SET
                    success_count = success_count + excluded.success_count,
                    failure_count = failure_count + excluded.failure_count,
                    confidence = CAST(success_count + excluded.success_count AS REAL) /
                        (success_count + failure_count + excluded.success_count +
                         excluded.failure_count),
                    evidence_reference = excluded.evidence_reference,
                    last_seen_at = excluded.last_seen_at
                """,
                (
                    *payload.values(),
                    success_increment,
                    failure_increment,
                    float(success_increment),
                    utc_now(),
                ),
            )

    def save_browser_checkpoint(
        self,
        *,
        job_key: str,
        adapter: str,
        origin: str,
        page_url: str,
        phase: str,
        form_fingerprint: str,
        completed_fields: tuple[str, ...],
        answer_fingerprints: Mapping[str, str],
        state: str,
        last_error_category: str = "",
        event_type: EventType = EventType.BROWSER_CHECKPOINTED,
    ) -> None:
        payload = {
            "adapter": adapter,
            "origin": origin,
            "page_url": page_url,
            "phase": phase,
            "form_fingerprint": form_fingerprint,
            "completed_fields": list(completed_fields),
            "answer_fingerprints": dict(answer_fingerprints),
            "state": state,
            "last_error_category": last_error_category,
        }
        assert_no_secrets(payload)
        now = utc_now()
        with self.connection() as connection:
            job_row = connection.execute(
                "SELECT state FROM jobs WHERE job_key = ?", (job_key,)
            ).fetchone()
            if job_row is None:
                raise DatabaseError(f"job not found: {job_key}")
            connection.execute(
                """
                INSERT INTO browser_checkpoints(
                    job_key, adapter, origin, page_url, phase, form_fingerprint,
                    completed_fields_json, answer_fingerprints_json, state,
                    last_error_category, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(job_key) DO UPDATE SET
                    adapter = excluded.adapter,
                    origin = excluded.origin,
                    page_url = excluded.page_url,
                    phase = excluded.phase,
                    form_fingerprint = excluded.form_fingerprint,
                    completed_fields_json = excluded.completed_fields_json,
                    answer_fingerprints_json = excluded.answer_fingerprints_json,
                    state = excluded.state,
                    last_error_category = excluded.last_error_category,
                    updated_at = excluded.updated_at
                """,
                (
                    job_key,
                    adapter,
                    origin,
                    page_url,
                    phase,
                    form_fingerprint,
                    json.dumps(list(completed_fields), ensure_ascii=False),
                    json.dumps(dict(answer_fingerprints), ensure_ascii=False, sort_keys=True),
                    state,
                    last_error_category,
                    now,
                ),
            )
            current_state = ApplicationState(job_row["state"])
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=event_type,
                from_state=current_state,
                to_state=current_state,
                payload=payload,
            )

    def get_browser_checkpoint(self, job_key: str) -> BrowserCheckpoint | None:
        with self.connection() as connection:
            row = connection.execute(
                "SELECT * FROM browser_checkpoints WHERE job_key = ?", (job_key,)
            ).fetchone()
        if row is None:
            return None
        return BrowserCheckpoint(
            job_key=row["job_key"],
            adapter=row["adapter"],
            origin=row["origin"],
            page_url=row["page_url"],
            phase=row["phase"],
            form_fingerprint=row["form_fingerprint"],
            completed_fields=tuple(json.loads(row["completed_fields_json"])),
            answer_fingerprints=dict(json.loads(row["answer_fingerprints_json"])),
            state=row["state"],
            last_error_category=row["last_error_category"],
            updated_at=row["updated_at"],
        )

    def delete_browser_checkpoint(self, job_key: str) -> bool:
        with self.connection() as connection:
            cursor = connection.execute(
                "DELETE FROM browser_checkpoints WHERE job_key = ?", (job_key,)
            )
        return cursor.rowcount == 1

    def events_for(self, job_key: str) -> list[dict[str, Any]]:
        with self.connection() as connection:
            rows = connection.execute(
                "SELECT * FROM application_events WHERE job_key = ? ORDER BY created_at, rowid",
                (job_key,),
            ).fetchall()
        return [
            {
                **dict(row),
                "payload": json.loads(row["payload_json"]),
            }
            for row in rows
        ]

    def record_job_event(
        self,
        job_key: str,
        event_type: EventType,
        payload: Mapping[str, Any],
    ) -> None:
        assert_no_secrets(payload)
        with self.connection() as connection:
            current = self._job_state(connection, job_key)
            self._insert_event(
                connection,
                job_key=job_key,
                event_type=event_type,
                from_state=current,
                to_state=current,
                payload=payload,
            )

    def integrity_check(self) -> str:
        with self.connection() as connection:
            result = connection.execute("PRAGMA integrity_check").fetchone()[0]
            rows = connection.execute(
                "SELECT metadata_json FROM jobs UNION ALL "
                "SELECT payload_json FROM application_events UNION ALL "
                "SELECT completed_fields_json FROM browser_checkpoints UNION ALL "
                "SELECT answer_fingerprints_json FROM browser_checkpoints"
            ).fetchall()
        for row in rows:
            assert_no_secrets(json.loads(row[0]))
        return str(result)

    @staticmethod
    def _job_state(
        connection: sqlite3.Connection, job_key: str
    ) -> ApplicationState:
        row = connection.execute(
            "SELECT state FROM jobs WHERE job_key = ?", (job_key,)
        ).fetchone()
        if row is None:
            raise DatabaseError(f"job not found: {job_key}")
        return ApplicationState(row["state"])

    @staticmethod
    def _insert_event(
        connection: sqlite3.Connection,
        *,
        job_key: str,
        event_type: EventType,
        from_state: ApplicationState | None,
        to_state: ApplicationState | None,
        payload: Mapping[str, Any],
    ) -> None:
        assert_no_secrets(payload)
        connection.execute(
            """
            INSERT INTO application_events(
                event_id, job_key, event_type, from_state, to_state,
                payload_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid4()),
                job_key,
                event_type.value,
                from_state.value if from_state else None,
                to_state.value if to_state else None,
                json.dumps(dict(payload), ensure_ascii=False, sort_keys=True),
                utc_now(),
            ),
        )

    @staticmethod
    def _job_from_row(row: sqlite3.Row) -> JobRecord:
        offer = JobOffer(
            source=row["source"],
            source_job_id=row["source_job_id"],
            source_url=row["source_url"],
            employer=row["employer"],
            title=row["title"],
            country=row["country"],
            application_url=row["application_url"],
            ats_platform=row["ats_platform"],
            language=row["language"],
            metadata=json.loads(row["metadata_json"]),
        )
        return JobRecord(
            job_key=row["job_key"],
            state=ApplicationState(row["state"]),
            offer=offer,
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )
