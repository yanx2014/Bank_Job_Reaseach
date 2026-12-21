"""Generate the human reference directly from the active LinkedIn YAML policy."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "recherche_emploi/config/linkedin_search_criteria.yaml"
OUTPUT = "docs/JOB_SEARCH_STRATEGY.md"


def render(root: Path = ROOT) -> str:
    source = (root / SOURCE).read_text(encoding="utf-8")

    def section(name):
        match = re.search(rf"^{re.escape(name)}:\n(.*?)(?=^\S|\Z)", source, re.M | re.S)
        if not match:
            raise ValueError("search_policy_section_missing")
        return match[1]

    def scalar(pattern, text=source):
        match = re.search(pattern, text, re.M)
        if not match:
            raise ValueError("search_policy_value_missing")
        return match[1].strip().strip('"')

    query = scalar(r'^  common_query: (.+)$', section("search"))
    # Parse only the documented policy subset. Do not silently accept a new shape.
    date = scalar(r'^    fr: (.+)$', section("search").split("  date_posted:\n", 1)[1])
    level = scalar(r'^    fr: (.+)$', section("search").split("  experience_level:\n", 1)[1])
    job_types = re.findall(r'^      fr: "(.+)"$', section("search").split("  job_types:\n", 1)[1], re.M)
    salaries = {country: scalar(rf'^    {country}: (\d+ [A-Z]{{3}})$', section("search"))
                for country in ("US", "FR", "GB")}
    unknown_salary_action = scalar(r'^  salary_unknown_action: (.+)$', section("search"))
    salary_range_basis = scalar(r'^  salary_range_basis: (.+)$', section("search"))
    if (salary_range_basis != "maximum" or unknown_salary_action != "PASS"
            or scalar(r'^  sponsorship_not_stated_action: (.+)$', section("search")) != "PASS"):
        raise ValueError("unsupported_salary_policy")
    markets = re.findall(r'^    ui_label: "(.+)"$', section("markets"), re.M)
    boundaries = re.findall(r'^    - "(.+)"$', section("exact_results_boundary").split("  english_meaning:", 1)[0], re.M)
    qualification = section("qualification")
    gates = re.findall(r'^    - "(.+)"$', qualification, re.M)
    skill_minimum = scalar(r'^  minimum_explicit_skill_matches: (\d+)$', qualification)
    limit = scalar(r'^  maximum_confirmed_applications_per_legal_entity_city: (\d+)$', qualification)
    market_thresholds = {
        country: {"amount": int(value.split()[0]), "currency": value.split()[1]}
        for country, value in salaries.items()
    }
    for path, key in (
        ("config/eligibility_policy.json", "search_preferences"),
        ("recherche_emploi/config/job_search_keywords.json", "scope"),
        ("profile/job_application/candidate_profile.json", "career_preferences"),
    ):
        projection = json.loads((root / path).read_text(encoding="utf-8"))[key]
        if (projection["minimum_annual_base_salary_by_market"] != market_thresholds
                or projection["max_confirmed_applications_per_legal_entity_city"] != int(limit)
                or projection["sponsorship_not_stated"] != "pass"):
            raise ValueError(f"search_policy_projection_mismatch: {path}")
    if len(job_types) != 1 or len(markets) != 3 or not gates or not boundaries:
        raise ValueError("search_policy_shape_changed")
    experience_max = scalar(r'^  max_required_experience_years: (\d+)$', section("search"))
    if scalar(r'^  experience_range_basis: (.+)$', section("search")) != "minimum":
        raise ValueError("unsupported_experience_range_basis")
    france_size = scalar(r'^    FR_minimum_global_employees: (\d+)$', section("search"))
    uk_size = scalar(r'^    GB_minimum_global_employees: (\d+)$', section("search"))
    digest = hashlib.sha256(source.encode("utf-8")).hexdigest()
    lines = ["# Stratégie de recherche active", "",
             f"Référence générée depuis `{SOURCE}` (version {scalar(r'^version: (\d+)$')}).",
             f"Empreinte du texte source : `{digest}`.", "",
             "Ne pas modifier ce document directement. Modifier la politique validée puis",
             "exécuter `python scripts/job_search_policy.py --write`.", "",
             "## Requête et filtres", "", f"Requête exacte : {query}", "",
             f"Publication : {date}. Niveau : {level}. Types : {' et '.join(job_types)}.",
             f"Rejeter toute exigence minimale obligatoire supérieure à {experience_max} an(s), même si le candidat possède davantage d’expérience. Durée non précisée : critère satisfait.",
             "Fourchettes : 0–3, 1–3 et 1–5 ans passent le filtre ; 2–5 ans échoue. Utiliser la borne inférieure comme minimum obligatoire et vérifier séparément que le candidat la satisfait.",
             f"Entreprise : groupe américain de toute taille aux États-Unis ; au moins {france_size} salariés dans le monde en France et {uk_size} au Royaume-Uni.",
             "Siège américain et effectif requis vérifiés ; sinon revue. Sponsoring US/UK disponible ou non communiqué accepté ; indisponibilité explicite refusée.",
             f"Salaire de base annuel minimum : {salaries['US']} (US), {salaries['FR']} (France), {salaries['GB']} (Royaume-Uni).",
             "Critère salarial PASS si le salaire ou le maximum de la fourchette atteint le seuil, "
             f"ou si le salaire est non communiqué ({unknown_salary_action}).",
             "Critère salarial FAIL si le salaire ou le maximum de la fourchette est inférieur au seuil.",
             "Télétravail US depuis la France ou les États-Unis ; hybride ou sur site aux États-Unis. Pour les marchés France et Royaume-Uni, vérifier le lieu réel de travail et les exigences d'autorisation.",
             "Recherche quotidienne : LinkedIn, Indeed, sites carrière, Greenhouse, Lever, Ashby et Workday. Les alertes Gmail sont reportées.",
             "Easy Apply et candidature classique utilisent ces mêmes filtres ; seul le filtre",
             "Candidature simplifiée distingue les deux modes.", "",
             "## Ordre des marchés", ""]
    lines += [f"{i}. {market}" for i, market in enumerate(markets, 1)]
    lines += ["", "Terminer les résultats exacts pertinents du marché avant de passer au suivant.",
              "", "## Frontière des résultats exacts", ""]
    lines += [f"- {boundary}" for boundary in boundaries]
    lines += ["", "Ne pas analyser, enregistrer ni postuler sous cette frontière.",
              "Consigner uniquement la frontière dans search_runs.csv et passer au marché suivant.",
              "", "## Qualification", "",
              "Compatibilité LinkedIn faible : rejeter localement, ne pas postuler et ne pas inviter le recruteur.",
              "Compatibilité moyenne, élevée ou absente : qualification complète, sans niveau inventé.", ""]
    lines += [f"- `{gate}`" for gate in gates]
    lines += ["", f"Minimum de compétences explicitement vérifiées : {skill_minimum}.",
              f"Maximum de candidatures confirmées par entité juridique et par ville : {limit}.", "",
              "Les filtres ne dispensent jamais des critères d'éligibilité ni de l'anti-doublon.",
              "Après toute soumission confirmée : capture CSV commune et synchronisation GitHub",
              "vérifiée. Un résultat ambigu autorise seulement une réconciliation en lecture seule.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    expected = render()
    target = ROOT / OUTPUT
    if args.write:
        target.write_text(expected, encoding="utf-8", newline="\n")
    elif not target.is_file() or target.read_text(encoding="utf-8") != expected:
        raise ValueError("search_reference_requires_regeneration")
    print("search_reference_validated")


if __name__ == "__main__":
    main()
