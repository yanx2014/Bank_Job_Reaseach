# Application Language Policy

## Authoritative rule

The language of the original job posting controls the entire application workflow.

- If the job posting is in English, every application element must be in English: resume, cover letter, form answers, free-text responses, supporting messages, filenames where relevant, and all questions asked to Yann in the ChatGPT conversation.
- If the job posting is in French, every application element and every question asked to Yann must be in French.
- Do not infer the application language from the ATS or LinkedIn interface language.
- Do not mix French and English inside one application unless the employer explicitly requests bilingual content.
- For a bilingual posting, use the language used for the main job description; if this remains ambiguous, stop and request a decision.
- Detect and lock the application language before preparing documents or entering any form data.
- If the available CV or cover letter is in the wrong language, stop and retrieve the correct-language version before continuing.

## Canonical application documents

- French: `recherche_emploi/cv/pdf/CV_Yann-Emmanuel_BROU.pdf`
- English: `recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf`
- All other resume variants are archives and are not eligible for applications.

Before every LinkedIn or external ATS application, validate the canonical document SHA-256 against the latest explicit user-approved manifest. Compare the LinkedIn document when available; discrepancies require review and never trigger automatic replacement. Never replace a French document with an English document, or conversely.
