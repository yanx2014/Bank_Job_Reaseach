# 0002 — UK and large American employer search criteria

Status: accepted on 2026-12-20 by the project owner.

Change: [issue #5](https://github.com/yanx2014/Bank_Job_Reaseach/issues/5).

Decision: Search US, France, then UK. American parent headquarters is required
in every market. France and UK require at least 1,000 global employees; US roles
have no minimum. US-market remote work from France or the US requires explicit
location evidence; hybrid/on-site work must be US-based. France and UK roles
must permit their local work location. UK sponsorship must be confirmed.

Consequences: Missing employer/location or required size evidence leads to review.
Current preflight re-evaluates unfinished offers without modifying historical
submissions, and quarantines ambiguous submission outcomes for reconciliation.
The canonical YAML and its generated reference define the search policy; the
JSON projection, schema, tracking contracts and regression tests enforce it.

Acceptance: 320 full regression tests passed on Windows Python 3.12; independent
review and 37 focused QA tests passed; all project health validators passed.
