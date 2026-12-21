# 0004 — Shared search engine and criteria

Status: accepted design, implementation tracked in issue #7.

The user approved a single shared read-only engine for company, tracked-company and job-platform discovery. A dedicated analyst per worker and a deterministic checklist hook replace independent second LLM review. The analyst session rotates after ten completed offers with persisted findings. Source and refusal patterns are tested before promotion.

The current market criteria supersede the sponsorship and compensation details in prior decisions: market base thresholds are USD 120,000, EUR 48,000 and GBP 48,000, with undisclosed salary passing. Explicit sponsorship refusal in the US or UK fails; nondisclosure passes if the offer was fully inspected. The confirmed application limit is two per legal entity per city, across relevant cities of a group. Low LinkedIn fit produces a local refusal.

Keep private operational state local, share code and non-sensitive traceability, and report actual acceptance evidence and incomplete coverage.
