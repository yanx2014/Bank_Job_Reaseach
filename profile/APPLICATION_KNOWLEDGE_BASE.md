# Application Knowledge Base

This file stores only verified, reusable answers and evidence from completed or prepared job applications. It must be updated after each application. Never store passwords, one-time verification codes, security answers, session cookies, or other authentication secrets.

## Identity and contact

- Full name: Yann-Emmanuel BROU
- Preferred pronouns: He/Him
- Current residence: Nanterre, France
- Postal code: 92000
- General location when a free-text location is requested: Nanterre, France. Current street address is unknown; leave an optional street field blank and ask only if mandatory.
- Date of birth: 7 December 2002 (application format: `07/12/2002` when DD/MM/YYYY is requested)
- Email: yann.brou222@outlook.com
- Application email policy: use only the verified candidate email listed above. Enter it once in the designated email field; repeat it only when the form explicitly provides an email-confirmation field. Never repeat it in cover messages, notes, or unrelated fields.
- Phone: +33 7 63 74 88 36
- LinkedIn: https://www.linkedin.com/in/yann-emmanuel-brou/
- French citizen: Yes

## Education

- ECE Paris, Engineering Degree in Computer Science - Information Systems & Cybersecurity
- Verified undergraduate disciplines for application checkboxes: Cybersecurity and Entrepreneurship
- Attendance: September 2022 to June 2025
- OMNES Education London School, international semester in Computer Engineering, 2023
- ESIGELEC, integrated preparatory programme, 2020 to 2022

## Reusable application-form mappings

- User confirmation on 2026-10-08: the phone device type is always `Mobile`. Reuse this choice without asking again; the reusable answer is recorded in `profile/job_application/reusable_form_answers.csv`.
- User instruction on 2026-10-08: answer `No` by default to optional non-factual consent, preference, and promotional questions; reject promotional offers. Answer `Yes` to a mandatory condition or required acknowledgement checkbox only after reading its label. This default never applies to factual, eligibility, legal-declaration, work-authorization, sponsorship, diversity, or disability questions; those require a verified fact or explicit scoped answer. The reusable policies are recorded in `profile/job_application/reusable_form_answers.csv`.

- Greenhouse school and university mapping: search the available predefined choices for `ECE Paris` and close name variants first. Select `Other` only when no exact ECE Paris entry exists; never substitute `University of Paris`, which is a different institution. Retain ECE Paris as the verified school in the main education record.
- Greenhouse degree mapping: `Engineer's Degree`.
- Greenhouse primary education discipline: `Information Systems` when the form allows only one choice, because it is the closest exact predefined match to the verified degree specialization in Information Systems & Cybersecurity.
- Verified undergrad disciplines for multi-select or checkbox fields: `Cybersecurity` and `Entrepreneurship`. Use those exact predefined choices only and leave `Computer Science`, `Information Systems`, and `Other` unchecked unless Yann later changes this fact.
- Graduation status: `I've already graduated`.
- Education form dates: September 2022 to June 2025.
- Relevant internship experience at a proprietary trading firm: No.
- Job discovery source when found through LinkedIn: `LinkedIn`.

These mappings are reusable only when the future form offers equivalent labels. Never replace the verified underlying facts merely to fit a dropdown.

## Work authorization

Answer work-authorization and sponsorship questions country by country; never assume that every foreign role requires sponsorship.

- France: Authorized through French citizenship; no employer sponsorship required.
- Luxembourg: Authorized to work as a French/EU citizen under EU free-movement rules; no employer sponsorship required. Residence-registration formalities may apply.
- Switzerland: French/EU citizens generally do not require employer sponsorship under the EU–Switzerland free-movement framework, but cantonal work/residence permit or notification formalities may apply. Read the exact form wording before answering.
- United Kingdom: Not currently authorized to work; employer sponsorship required now and in the future because no UK immigration status or visa has been declared.
- United States: French citizenship alone does not confer US work authorization. Existing US status has not been verified; ask in English when first required by a US application.

Official basis checked on 2026-09-21: EU nationals generally do not need a work permit elsewhere in the EU; Luxembourg confirms EU citizens' right to work; Switzerland applies the free-movement framework to French citizens; UK free movement for EU citizens ended on 31 December 2020.

## Verified professional experience

- User confirmation on 2026-10-08: the CV and LinkedIn contain the complete employer history; no other company has employed Yann. Resolve previous-employer questions against that history and known employer aliases. Ask again only for an identity or group-affiliation ambiguity. The reusable rule is recorded in `profile/job_application/reusable_form_answers.csv`.

- Safran Transmission Systems - Data Analyst Apprentice, Sales Division: October 2023 to November 2025 in the current reference CV.
- Technfirms - Founder, Automation & AI Agents: October 2025 to September 2026.
- ECE Paris - Student Ambassador: October 2023 to July 2024.
- OMNES Education - Sales Assistant, Student Guidance: July 2023 to September 2023.

Do not total overlapping roles twice. For each offer, calculate only the relevant and defensible experience against the employer's stated requirement.

- Explicit exclusion: AKE Chile and any Chile internship belong to another person and must never be attributed to Yann.

## Verified skills

- Data and BI: Python, SQL, Power BI, DAX, Power Query, Excel, VBA, SAP, OCR.
- Automation: Power Automate, Power Apps, SharePoint, REST APIs, OpenAI API, Claude Code, Vapi, scheduled Linux tasks.
- Business analysis: requirements gathering, process analysis, reporting, data quality, user enablement, governance, compliance, workflow improvement.
- Languages: French native; English B2, TOEIC 800.
- Application-language entry rule confirmed on 2026-10-08: add both French and English to every application, even when the ATS language section is optional. If `Bilingual` is offered for both language entries, select it for both. Otherwise, select `Native language` for French when offered, or the highest recognized French proficiency available. For English, select `Advanced` when offered; if it is absent, select the recognized proficiency choice immediately below the highest available choice. Use English `B2` only when an A1-C2 CEFR choice is mandatory. Do not volunteer the TOEIC score unless the form specifically requests a test or score. Do not infer a French CEFR level; ask if an A1-C2 choice is mandatory for French.

## Application language

Apply `config/APPLICATION_LANGUAGE_POLICY.md`. The job posting's language controls all documents, form answers, messages, and questions asked to Yann in ChatGPT.

- Mandatory-language gate: if an offer explicitly requires a language that is not verified in Yann's profile, skip the offer. Do not infer proficiency. A language described only as preferred, advantageous, or a plus is not an automatic exclusion.

## Motivation messages

- Apply `config/MOTIVATION_MESSAGE_POLICY.md` to every motivation message.
- Start directly with verified value and relevant evidence after the greeting.
- Never state or repeat the job offer or job title in the motivation message.
- Avoid dashes and unnecessary hyphens; use a hyphen only when a word genuinely requires it.
- Never repeat contact details in the message.
- Proofread after edits so deleted sentences do not leave fragments or merged words.

## Reusable-document references

- French reference CV: `recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU.pdf`
- English reference Resume: `recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf`
- Archived variants: `recherche_emploi/cv/pdf/archive/` — never use for an application.

## Learning loop after every application

The channel-independent completion hook is `scripts/post_application_capture.py`.
It must run after every technically confirmed application and before the workflow
is considered complete. If capture fails, reconcile only the CSV projection from
the safe report or receipt; never repeat the submission.

Append or update only verified information that can improve future applications:

- Employer, job title, country, offer language, source URL and application platform.
- Every new form question and the exact answer approved by Yann.
- Promote each reusable non-secret answer to `profile/job_application/reusable_form_answers.csv`; keep sensitive, temporal, or application-specific answers in the ignored private catalog and never store secrets.
- Country-specific work-authorization and sponsorship answers.
- Education labels, degree mappings and date formats accepted by the platform.
- Skills matched to the offer and the evidence used.
- Mandatory years-of-experience requirement and the defensible experience calculation.
- Documents used, submission status, timestamp and any assessment or follow-up step.

Do not reuse an employer-specific answer as a universal fact unless it is independently verified and clearly marked reusable.

## LinkedIn search configuration

Use the complete filter set below for each of the five country searches. Do not begin screening until every filter has been verified in LinkedIn's **All filters** dialog.

- Keyword/title: `analyst`
- Date posted: Past week (last 7 days)
- Experience level: Entry level
- Employment types: Full-time and Contract
- Industries: Financial Services, Banking, and Investment Banking
- Country/location: one country at a time — Luxembourg, Switzerland, France, United Kingdom, and United States
- Workplace type: unrestricted
- Easy Apply: unrestricted
- Sort order: no user-defined restriction; process the displayed results from first to last
- Manual eligibility checks still required: exclude internships based on both title and full description; require at least two verified skills; meet any stated minimum years; and skip offers with a mandatory unsupported language.

## Operational application workflow

- Before each application run, obtain current LinkedIn result counts for France, United Kingdom, United States, Luxembourg, and Switzerland.
- Process countries in ascending order of current result count, finishing with the country that has the most offers.
- Current order checked on 2026-09-21: Luxembourg (11), Switzerland (21), France (41), United Kingdom (309), United States (2,184).
- Reject any internship when the title or the full description indicates internship, intern, stage, stagiaire, placement, or an equivalent label.
- Require at least two verified skill matches.
- Apply only when Yann meets the stated required years of experience; if no experience duration is stated, this gate passes.
- Skip an offer when it explicitly requires a language that Yann does not speak. Current verified languages are French (native) and English (B2, TOEIC 800). Treat preferred or optional languages as a weakness, not an automatic rejection.
- Use the offer's language for the CV, form answers, and ChatGPT questions.
- After an offer has been completed, rejected, or otherwise finished, close its job and application tabs. Keep only tabs still needed for active work to avoid unnecessary memory use.
- Form-filling authorization: Yann has approved completing all fields on ATS and job-application websites without pausing, including contact details and document uploads.
- Continue to use the approval gate before every final submission. Filling a form is authorized; clicking the final submit/send/apply action is not authorized until Yann approves the prepared application.

## Screening decisions

- 2026-09-21 — DZ PRIVATBANK AG, `Business Analyst (m|w|d) Operations/Services`, Luxembourg (LinkedIn job 4413219401): skipped. The role is not an internship and passes the skill-match and experience-duration gates, but the posting explicitly requires very good German and English. German proficiency is not verified for Yann, so the mandatory-language gate fails. The job and candidate-account tabs were closed without creating an account or submitting an application.
- 2026-09-21 — Mediobanca, `Operations Analyst - Mediobanca Management Company S.A.`, Luxembourg (LinkedIn job 4448360659): eligible for application. It is not an internship; English is mandatory and French/Italian are only desirable; it has at least two verified matches (Excel, reporting/data analysis, stakeholder support, operational process work); and no minimum years are stated. Application not submitted because `mediobanca.intervieweb.it` returned only `Your request was blocked.` The blocked portal and job tabs were closed.

- 2026-09-21 — AlphaOmega Asset Management Solution, `Software Engineer - Python (F/M)`, Luxembourg (LinkedIn job 4296070842): submitted successfully at 20:20 UTC through the employer website. Eligibility basis: not an internship; English posting; French/EU citizen authorized to work in Luxembourg without sponsorship; at least two verified matches including Python, SQL, data workflow automation, process improvement, and business requirements; the stated 1 to 3 years of relevant experience was met using verified Python and automation work. Documents and text: English reference CV plus a concise English motivation message following `config/MOTIVATION_MESSAGE_POLICY.md`. The employer displayed a confirmation thanking Yann for applying and stated that matching candidates would be contacted within three weeks. The application tab was closed and the fully filtered Luxembourg LinkedIn results tab was left open.

## Current pilot

- Employer: DV Trading
- Role: Junior Trading Operations Analyst
- Location: London, United Kingdom
- Platform: Greenhouse
- Language: English
- Pronouns: He/Him
- UK work authorization: No
- Sponsorship required now or in the future: Yes
- Visa detail: No current UK visa declared; employer sponsorship required.
- University list selection: Other (ECE Paris was absent from the complete 195-option list; University of Paris is not equivalent).
- School selection: Other only after searches for ECE Paris and close French/English name variants returned no exact institution match.
- Degree selection: Engineer's Degree.
- Primary discipline: Information Systems (closest exact predefined match after reviewing all 72 discipline choices).
- Undergrad disciplines: Cybersecurity and Entrepreneurship (the two verified exact matches in the complete 83-option checkbox list; Computer Science, Information Systems, and Other left unchecked).
- Graduation selection: I've already graduated.
- Proprietary-trading internship experience: No.
- Country of residence: France.
- Source: LinkedIn.
- Candidate Personal Data Disclosure: acknowledged for this application.
- DV Trading Privacy Policy: read and agreed for this application.
- Document attached: `recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU_EN.pdf`.
- Candidate email: verified sole candidate email listed in the Identity and contact section.
- Status: Submitted successfully on 2026-09-21 at 19:25 UTC. Greenhouse displayed `Thank you for applying` and confirmed receipt. English resume attached; corrected disciplines, sole email, and UK sponsorship answers were used.

## Duplicate-prevention registry

- Canonical registry: `data/job_application_registry.csv`; synchronized machine-readable mirror: `data/job_application_registry.json`.
- Before opening or analyzing any offer, run `python scripts/job_registry.py check` with its stable source ID. If no source ID exists, use company, title and country.
- A `BLOCK_ALREADY_SUBMITTED` result is a hard stop: never open a new form or submit that offer again.
- For `MATCH_EXISTING`, resume or review the saved record; never create a duplicate row.
- Record every screened offer immediately, including eligible, ineligible, blocked and out-of-scope decisions. Update the same record after each application-state change.
- Run `python scripts/job_registry.py validate` before committing registry changes.

## KPMG SuccessFactors mappings

Verified on 2026-09-22 for KPMG Luxembourg application 1966:

- Salutation: `Mr.`
- Phone country code: `FRA (+33)`; enter the national mobile number without the leading zero.
- Country/Region: `France`; City: `Nanterre`; Citizenship: `France`; Country/Region of Residence: `France`.
- University question: `Other`. ECE Paris was absent after reviewing all 61 predefined university options.
- Other jobs to keep if employed by KPMG Luxembourg: `No` for the October 2026 start, because the verified independent role ends in September 2026.
- Regulator, government entity or elected official: `No`.
- Legal right to work in Luxembourg without sponsorship: `Yes (I'm an EU National / I hold a valid work permit in Luxembourg)`.
- Optional KPMG job and career notifications: both disabled.
- English CV uploaded: `recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU_EN.pdf`.
- Data privacy statement: accepted.
- Postal code and date of birth are verified in the Identity and contact section. Optional street, house number and postal box remain blank until verified.
- Never store the KPMG password or verification codes in this repository.
