# AI and Software Engineering Job Search

Yann-Emmanuel Brou's job-search workspace for Forward Deployed Engineer, Applied AI Engineer and Software Engineer opportunities in the United States, France and United Kingdom.

The current search configuration, application documents and tracking code are maintained on the [project handbook](docs/README.md). The criteria below incorporate the latest approved salary rule.

| Criterion | Current requirement |
| --- | --- |
| Priority roles | Forward Deployed Engineer, Applied AI Engineer, Software Engineer |
| Related roles | AI Agent Engineer, Agentic AI Engineer, Generative AI Engineer, LLM Engineer, AI Solutions Engineer, AI Integration Engineer and AI Automation Engineer, when the responsibilities match the verified profile |
| United States | American companies of any size, remote from France or the US, hybrid or on-site in the US |
| France | American companies with at least 1,000 global employees, remote, hybrid or on-site |
| United Kingdom | American companies with at least 1,000 global employees, remote, hybrid or on-site, with compatible or undisclosed sponsorship |
| Relocation | Open to relocation within France or to the United States or United Kingdom |
| Experience | Early career, 0–1 years. Ranges starting at zero or including one year (0–3, 1–3, 1–5) pass the experience filter. Verify the mandatory minimum against demonstrated relevant experience. |
| Employment | Full-time employment. Internships, apprenticeships, part-time work and independent contracting are excluded |
| Posting age | Published within the last 30 days, verified against the official vacancy |
| Employer size and sector | Any size in the US; at least 1,000 global employees in France and the UK; any relevant sector |
| Annual base salary | USD 120,000 (US), EUR 48,000 (France), GBP 48,000 (UK). Bonuses, commissions and equity are excluded |
| Languages | French and English. The original posting language determines application documents and answers |

The salary check passes when a disclosed base salary or the maximum of a published range reaches the market-specific threshold, or when salary is undisclosed. For example, USD 100,000–150,000 passes and USD 80,000–110,000 fails. Record the currency and the source and date of any exchange-rate conversion.

For U.S. remote roles, verify whether working from France is permitted. For relocation, check the vacancy's work-authorisation and sponsorship requirements. The candidate confirms authorization in the US and UK with sponsorship required. Undisclosed or available sponsorship passes the search gate; expressly unavailable sponsorship fails. Relocation willingness is recorded independently from work authorisation.

## Search and qualification

Run daily searches by country and role, processing the United States, France, then the United Kingdom. Use LinkedIn, Indeed, official company career sites, Greenhouse, Lever, Ashby and Workday. Gmail job-alert discovery is deferred.

Use each platform's available filters and verify the full posting. On Indeed, start with the 14-day filter and extend the review to the 30-day window using date order. Include searches without a seniority filter when relevant early-career vacancies are misclassified. On LinkedIn, finish the relevant exact matches before moving to another query or country.

Qualify every vacancy against the role, employer, location, employment, posting-age and salary requirements. Require at least two verified skill matches and check mandatory experience, languages and work authorisation. An explicit low LinkedIn match is rejected locally. Medium, high or unavailable match information proceeds through the full qualification process.

Deduplicate vacancies across sources using ATS identifiers, canonical URLs, employer and requisition references. Verify American parent headquarters and global employee count where required. Missing evidence requires review. Check the existing application history and the limit of two confirmed applications per legal entity per city. Record the reason for each decision and flag unresolved required information.

The daily search produces a shortlist. Applications proceed under the applicable user authorisation.

The [qualification policy](config/JOB_QUALIFICATION_POLICY.md), [search configuration](recherche_emploi/config/linkedin_search_criteria.yaml) and [role queries](recherche_emploi/config/job_search_keywords.json) provide the detailed rules.

## Application documents and evidence

Use the approved PDF matching the posting language at its existing path.

| Language | Reference document |
| --- | --- |
| French | [CV_Yann-Emmanuel_BROU.pdf](recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU.pdf) |
| English | [Resume_Yann-Emmanuel_BROU.pdf](recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf) |

Verify the document against the [validated manifest](profile/job_application/validated_documents.json) before attaching it. Changes to reference PDFs follow the [CV rules](recherche_emploi/regles/REGLES_CV.md) and require explicit user approval.

Use the [candidate profile](profile/job_application/candidate_profile.json) to answer forms and the [professional story catalogue](profile/job_application/project_story_catalog.json) to support cover letters. Select one main achievement and, where relevant, one supporting achievement. Cover letters follow the established four-paragraph company, candidate, contribution and meeting structure.

Candidate claims must be supported by approved evidence. Employer claims must be supported by the official vacancy or official company sources.

## Applications, outreach and tracking

The [job application guide](recherche_emploi/README.md) covers vacancies, alerts, documents, application files and interview preparation. The [ATS implementation guide](docs/ATS_AUTOMATION_IMPLEMENTATION.md) documents the SQLite state, deduplication, event history, browser preparation, checkpoints and local authentication integrations.

Record an application as submitted after technical confirmation. Capture its documents and events through the [post-application workflow](docs/POST_APPLICATION_CAPTURE.md) and verify GitHub synchronisation. Ambiguous submissions require reconciliation before another attempt.

The [mailbox tracking workflow](docs/MAILBOX_TRACKING.md) reconciles Gmail and Outlook messages with application records and preserves status history and evidence references. Inspect message content to distinguish acknowledgements, rejections, closed positions, assessments and interviews.

Direct email and LinkedIn outreach use the campaign's approved personalisation, templates, follow-ups, quotas and logs. The [outreach message template](templates/message_motivation.md) governs that channel. Recruiter invitations follow the configured identity, timing and duplicate checks after confirmed applications.

Store credentials in 1Password and keep private verification and session material in the designated local storage.
