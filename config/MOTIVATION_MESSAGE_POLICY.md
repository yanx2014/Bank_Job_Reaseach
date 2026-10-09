# Motivation Message Policy

Use these rules for every motivation message written for a job application.

## Language and evidence

1. Write in the language of the job posting.
2. Use only verified experience, skills, education, language ability, and work authorization from the application knowledge base.
3. Tailor the message to the employer and its work, but do not copy or paraphrase the job description mechanically.
4. The canonical channel specific rules in `recherche_emploi/regles/REGLES_MESSAGES_MOTIVATION_OFFRE.md` take precedence.

## Structure

1. Use an appropriate greeting for the language and context, such as `Madame, Monsieur,` or `Dear [Company] team,`.
2. Use exactly three short body paragraphs.
3. Paragraph 1 is primarily about the company or entity and why Yann wants to join it. Use one or two precise, verified facts about its business, strategy, current developments, organization, or demonstrated values. Keep any link to the role brief.
4. Do not turn paragraph 1 into a summary of the job description, a list of missions, or a generic statement that the role is interesting.
5. Paragraph 2 presents Yann's relevant education, main experience, actions, tools, and practical value. Use one strong verified proof instead of an exhaustive list.
6. Paragraph 3 is one concise sentence inviting an interview or discussion about his skills and possible contribution.
7. Mention work authorization or sponsorship only when relevant to the country or application, without creating an additional paragraph.
8. Close professionally in the language of the posting and sign `Yann-Emmanuel BROU`.
9. Keep the body between 100 and 140 words unless the application field imposes a stricter limit.
10. Do not add a separate paragraph describing future contributions, desired missions, or skills and technologies to develop. Do not disguise that removed paragraph by merging it into the final invitation.

## Style

1. Use clear, professional, human language.
2. Prefer specific evidence and outcomes over generic enthusiasm.
3. Avoid em dashes, en dashes, double hyphens, and decorative hyphens.
4. Use a hyphen only when a word genuinely requires it. Prefer rephrasing optional hyphenated compounds.
5. Do not use hyphen bullets inside the message.
6. Do not include the candidate's email address, phone number, or other contact details in the message. Those belong only in their designated form fields.
7. Proofread after removing or rewriting any sentence. Do not preserve accidental fragments.
8. Keep the short structure even when the job posting contains many missions.
9. Check that paragraph 1 could not be reused for another employer by changing only the company name.

## Preferred pattern

`[Appropriate greeting]`

`I want to join [company or entity] because [precise, verified fact about its business, strategy, current development, organization, or demonstrated values]. [Credible reason this specific fact makes the company attractive, with at most a brief link to the role or field.]`

`My verified education and experience in [relevant actions, tools, and practical value] have prepared me to [verified correspondence with the central need].`

`I would be pleased to discuss my skills and the contribution I could make to [company or team].`

`[Professional closing]`  
`Yann-Emmanuel BROU`

This pattern is guidance, not text to copy verbatim. Each message must sound specific to the employer while following the rules above.

## Executable rendering

Use templates/motivation_message_fr.txt or templates/motivation_message_en.txt
with scripts/generate_motivation_messages.py. Supply a structured offer and draft,
one selected evidence_id and traceable candidate/company claims. The canonical
CV path is read from the validated bilingual projection, never an old variant.
The historical templates/message_motivation.md is not the active job-message
template and must not drive the new generator.
