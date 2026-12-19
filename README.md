# AI and Software Engineering Job Search

Yann-Emmanuel Brou's job-search workspace for Forward Deployed Engineer, Applied AI Engineer and Software Engineer opportunities in the United States and France.

The current search configuration, application documents and tracking code are maintained on the [AI job-search branch](https://github.com/yanx2014/Bank_Job_Reaseach/tree/codex/ai-job-search-2026-12-19). The criteria below incorporate the latest approved salary rule.

| Criterion | Current requirement |
| --- | --- |
| Priority roles | Forward Deployed Engineer, Applied AI Engineer, Software Engineer |
| Related roles | AI Agent Engineer, Agentic AI Engineer, Generative AI Engineer, LLM Engineer, AI Solutions Engineer, AI Integration Engineer and AI Automation Engineer, when the responsibilities match the verified profile |
| United States | Relevant U.S. employers offering remote, hybrid or on-site positions |
| France | American technology companies offering remote, hybrid or on-site positions |
| Relocation | Open to relocation within France or to the United States |
| Experience | Early career, 0–3 years. Check each mandatory requirement against demonstrated relevant experience |
| Employment | Full-time employment. Internships, apprenticeships, part-time work and independent contracting are excluded |
| Posting age | Published within the last 30 days, verified against the official vacancy |
| Employer size and sector | Any company size and any relevant sector |
| Annual base salary | At least USD 120,000, or the equivalent in France. Bonuses, commissions and equity are excluded |
| Languages | French and English. The original posting language determines application documents and answers |

The salary check passes when a disclosed base salary or the maximum of a published range reaches USD 120,000, or when salary is undisclosed. For example, USD 100,000–150,000 passes and USD 80,000–110,000 fails. Record the currency and the source and date of any exchange-rate conversion.

For U.S. remote roles, verify whether working from France is permitted. For relocation, check the vacancy's work-authorisation and sponsorship requirements. Relocation willingness is recorded independently from work authorisation.

## Search and qualification

Run daily searches by country and role, processing the United States before France. Use LinkedIn, Indeed, official company career sites, Greenhouse, Lever, Ashby, Workday and Gmail job alerts.

Use each platform's available filters and verify the full posting. On Indeed, start with the 14-day filter and extend the review to the 30-day window using date order. Include searches without a seniority filter when relevant early-career vacancies are misclassified. On LinkedIn, finish the relevant exact matches before moving to another query or country.

Qualify every vacancy against the role, employer, location, employment, posting-age and salary requirements. Require at least two verified skill matches and check mandatory experience, languages and work authorisation. An explicit low LinkedIn match is rejected. Medium, high or unavailable match information proceeds through the full qualification process.

Deduplicate vacancies across sources using ATS identifiers, canonical URLs, employer and requisition references. Check the existing application history and the limit of two confirmed applications per legal entity. Record the reason for each decision and flag unresolved required information.

The daily search produces a shortlist. Applications proceed under the applicable user authorisation.

The [qualification policy](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/config/JOB_QUALIFICATION_POLICY.md), [search configuration](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/recherche_emploi/config/linkedin_search_criteria.yaml) and [role queries](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/recherche_emploi/config/job_search_keywords.json) provide the detailed rules.

## Application documents and evidence

Use the approved PDF matching the posting language at its existing path.

| Language | Reference document |
| --- | --- |
| French | [CV_Yann-Emmanuel_BROU.pdf](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU.pdf) |
| English | [Resume_Yann-Emmanuel_BROU.pdf](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf) |

Verify the document against the [validated manifest](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/profile/job_application/validated_documents.json) before attaching it. Changes to reference PDFs follow the [CV rules](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/recherche_emploi/regles/REGLES_CV.md) and require explicit user approval.

Use the [candidate profile](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/profile/job_application/candidate_profile.json) to answer forms and the [professional story catalogue](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/profile/job_application/project_story_catalog.json) to support cover letters. Select one main achievement and, where relevant, one supporting achievement. Cover letters follow the established four-paragraph company, candidate, contribution and meeting structure.

Candidate claims must be supported by approved evidence. Employer claims must be supported by the official vacancy or official company sources.

## Applications, outreach and tracking

The [job application guide](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/recherche_emploi/README.md) covers vacancies, alerts, documents, application files and interview preparation. The [ATS implementation guide](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/docs/ATS_AUTOMATION_IMPLEMENTATION.md) documents the SQLite state, deduplication, event history, browser preparation, checkpoints and local authentication integrations. The [production roadmap](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/docs/PRODUCTION_ROADMAP.md) records implementation and acceptance progress.

Record an application as submitted after technical confirmation. Capture its documents and events through the [post-application workflow](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/docs/POST_APPLICATION_CAPTURE.md) and verify GitHub synchronisation. Ambiguous submissions require reconciliation before another attempt.

The [mailbox tracking workflow](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/docs/MAILBOX_TRACKING.md) reconciles Gmail and Outlook messages with application records and preserves status history and evidence references. Inspect message content to distinguish acknowledgements, rejections, closed positions, assessments and interviews.

Direct email and LinkedIn outreach use the campaign's approved personalisation, templates, follow-ups, quotas and logs. The [outreach message template](https://github.com/yanx2014/Bank_Job_Reaseach/blob/codex/ai-job-search-2026-12-19/templates/message_motivation.md) governs that channel. Recruiter invitations follow the configured identity, timing and duplicate checks after confirmed applications.

Store credentials in 1Password and keep private verification and session material in the designated local storage.

## Autonomous application programme

The [production roadmap](docs/PRODUCTION_ROADMAP.md) defines the approved
implementation order, capability inventory and QA gates. The system will use
two specialized search and evaluation subagents, a ranked queue, private
candidate memory, an unanswered-question registry, persistent authorized
connections and a ten-application assisted Playwright pilot.

The confirmed CDPQ Workday application and its capture establish a successful
live pilot. Further ATS integration and non-interactive end-to-end acceptance
remain planned. The repository is public; new personal answers, application
artifacts and sessions belong in private local storage. Existing reference
document paths and historical records remain available during baseline
reconciliation.
