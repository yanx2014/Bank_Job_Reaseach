# Project handbook

Start with the [repository README](../README.md) and [repository instructions](../AGENTS.md). Configuration and executable tests govern runtime behavior.

| Need | Source |
|---|---|
| Work intake, risk, design, review and release traceability | [Engineering workflow](ENGINEERING_WORKFLOW.md) |
| Project architecture | [ATS architecture](ATS_AUTOMATION_ARCHITECTURE.md), [job search engine](JOB_SEARCH_ARCHITECTURE.md) |
| Implementation and setup | [Implementation guide](ATS_AUTOMATION_IMPLEMENTATION.md), [local security setup](PHASE_4_SETUP.md) |
| Search operations | [Search runbook](JOB_SEARCH_RUNBOOK.md), [search acceptance](JOB_SEARCH_ACCEPTANCE.md) |
| Current search requirements | [Search strategy](JOB_SEARCH_STRATEGY.md), [qualification policy](../config/JOB_QUALIFICATION_POLICY.md), [search configuration](../recherche_emploi/config/linkedin_search_criteria.yaml) |
| Application history and capture | [Registry](JOB_APPLICATION_REGISTRY.md), [capture](POST_APPLICATION_CAPTURE.md) |
| Tracking | [Mailbox tracking](MAILBOX_TRACKING.md), [collection rules](JOB_TRACKING_COLLECTION_RULES.md) |
| Deploy and recover | [Local production and recovery](LOCAL_PRODUCTION.md) |
| Durable design decisions | [Decision index](decisions/README.md), [approved plans](plans/README.md) |
| Verification | [Governance acceptance report](GOVERNANCE_ACCEPTANCE.md), [CI workflow](../.github/workflows/ats-automation-ci.yml) |

Historical records remain at their original paths. The [September automation registry](AUTOMATION_REGISTRY.md), [campaign summary](CAMPAIGN_SUMMARY.md), phase implementation/acceptance reports, dated incident and amendment reports are historical evidence. Check actual scheduled automation configuration before treating old schedules as active. Search Git history or GitHub issues/PRs for superseded decisions; check the current config before executing.
