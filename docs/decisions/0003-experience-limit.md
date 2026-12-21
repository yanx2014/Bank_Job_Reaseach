# 0003 — One-year mandatory experience limit

Status: accepted on 2026-12-20 by the project owner.

Change: [issue #6](https://github.com/yanx2014/Bank_Job_Reaseach/issues/6).

Decision: Search for roles requiring zero to one year of mandatory minimum experience. A mandatory minimum above one year fails even when the candidate has sufficient actual experience. A stated range whose lower bound is at most one year can pass if the candidate meets that minimum. Unspecified duration passes this criterion; missing relevant experience evidence for a positive minimum requires review.

Consequences: Version 11 updates the active policy, JSON projections, candidate preferences, generated strategy and eligibility and tracking code. Existing factual career information and historical job records are retained.

Acceptance: 323 full regression tests passed on Windows Python 3.12. Independent review passed 47 focused tests, including maximum boundary, missing/invalid evidence and cross-file consistency. All project health validators passed.
