# International Job Qualification Policy

This policy is authoritative for the LinkedIn and alert-based search across France, the United Kingdom, the United States, Luxembourg, and Switzerland.

## Mandatory gates before applying

An offer is eligible only if it passes every gate below.

1. **Country gate**
   - The role must be based in France, the United Kingdom, the United States, Luxembourg, or Switzerland.

2. **Recency gate**
   - The offer must have been posted or verifiably republished within the last 7 days when discovered.

3. **Contract gate**
   - Exclude every internship offer, including postings labelled `internship`, `intern`, or `stage`.
   - Current target contract types remain full-time employment and contract roles.

4. **Skills-overlap gate**
   - Extract the skills explicitly requested by the employer.
   - Compare them only with skills verified in `profile/APPLICATION_KNOWLEDGE_BASE.md` or an approved CV.
   - Apply only when Yann possesses at least two of the requested skills.
   - Record the two or more matched skills and the supporting evidence.
   - Never infer or invent a skill merely to pass this gate.

5. **Experience gate**
   - If the offer states a mandatory number of years of experience, Yann must meet the stated minimum before applying.
   - If the offer gives a range, use the lower bound as the mandatory threshold unless the wording clearly requires the upper bound.
   - Experience must be relevant or explicitly transferable to the requirement; do not count unrelated time without justification.
   - If no number of years is stated, this gate passes and the application may proceed.
   - A merely preferred or ideal experience level is recorded as a risk, not silently converted into a mandatory requirement.

6. **Indispensable-requirement gate**
   - Reject the offer when a clearly mandatory qualification, licence, language, work authorization, or technical competency is absent.
   - Sponsorship-dependent applications may proceed only when the employer does not rule out sponsorship and the user's country-specific status has been recorded accurately.

## Audit trail

For every qualified or rejected offer, record: offer URL/reference, company, title, country, language, posting date, contract type, explicit years requirement, Yann's relevant experience calculation, matched skills, missing mandatory requirements, gate-by-gate result, final decision, and evidence.

## Automation binding

- The deterministic implementation reads `config/eligibility_policy.json` and emits the gate evidence defined in `schemas/job_preflight.schema.json`.
- Required skills, mandatory experience, mandatory languages and indispensable requirements must be supplied as structured, evidence-backed facts. The engine does not infer them from ambiguous text.
- Missing information that prevents a reliable mandatory decision produces `needs_review`; it must never be converted silently into an automatic pass.
- Existing submitted job keys are blocked before ATS preparation. Existing unfinished records are resumed instead of duplicated.
- Any policy or verified-profile change must update the machine-readable policy and its regression tests in the same commit.

