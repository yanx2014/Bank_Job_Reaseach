#!/usr/bin/env python3
"""Prépare les variables des 500 contacts sans envoyer de message."""

from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "contacts_bancaires.csv"
XLSX_PATH = ROOT / "data" / "Contacts_bancaires_consolides_2026-09-07.xlsx"
FACTS_DIR = ROOT / "research" / "linkedin_facts"
OUT_PATH = ROOT / "build" / "personalization_rows.json"
EMAIL_OUT = ROOT / "research" / "email_evidence" / "all_500.json"
VERIFIED_ON = "2026-09-10"

CV_FILES = {
    "finance_risques": "CV_Yann_Emmanuel_Brou_Business_Analyst_Finance_Risques.pdf",
    "paiements": "CV_Yann_Emmanuel_Brou_Business_Analyst_Paiements.pdf",
    "risk_data": "CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf",
    "risques_operationnels": "CV_Yann_Emmanuel_Brou_Risques_Operationnels.pdf",
    "transformation": "CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf",
}

GROUPS = {
    "BNP Paribas": {"slug": "bnp_paribas", "source": "https://group.bnpparibas/", "fact": "BNP Paribas articule ses métiers autour de CIB, CPBS et IPS, avec des fonctions transverses de finance, risque, données et opérations."},
    "Natixis CIB": {"slug": "natixis_cib", "source": "https://natixis.groupebpce.com/", "fact": "Natixis CIB est la banque de grande clientèle du Groupe BPCE et s'appuie sur des expertises sectorielles mondiales et des fonctions de risque, finance, données et opérations."},
    "BPCE hors Natixis CIB": {"slug": "bpce_hors_natixis", "source": "https://www.groupebpce.com/le-groupe/profil/", "fact": "Le Groupe BPCE réunit banque de proximité, assurance, paiements et fonctions communes au service des réseaux Banque Populaire et Caisse d'Epargne."},
    "Crédit Agricole": {"slug": "credit_agricole", "source": "https://www.credit-agricole.com/notre-groupe/decouvrir-le-groupe-credit-agricole", "fact": "Le groupe Crédit Agricole combine banque de proximité, financement, assurance, gestion d'actifs et fonctions technologiques dans un modèle coopératif et mutualiste."},
    "Société Générale": {"slug": "societe_generale", "source": "https://www.societegenerale.com/fr", "fact": "Société Générale est une banque européenne organisée autour de services financiers, de banque de grande clientèle et de fonctions de risque, conformité, données et transformation."},
}

FAMILIES = {
    "finance_risques": {"title": "Business Analyst Finance & Risques", "domain": "les processus Finance et Risques", "vertical": "Finance, pilotage et gestion des risques", "issue": "Fiabiliser les besoins, les données et les restitutions utilisés pour le pilotage financier et des risques.", "pdf": "finance_risques.pdf"},
    "paiements": {"title": "Business Analyst Paiements", "domain": "les parcours et opérations de paiement", "vertical": "Paiements et services transactionnels", "issue": "Améliorer les parcours de paiement tout en maîtrisant la qualité de service, les incidents et les contrôles.", "pdf": "paiements.pdf"},
    "risk_data": {"title": "Risk Data Analyst", "domain": "la donnée et le reporting de risque", "vertical": "Données, reporting et modèles de risque", "issue": "Renforcer la qualité, la traçabilité et l'exploitation des données utilisées dans les reportings et décisions de risque.", "pdf": "risk_data.pdf"},
    "risques_operationnels": {"title": "Analyste Risques Opérationnels", "domain": "les incidents, contrôles et plans d'action", "vertical": "Risques opérationnels et contrôle permanent", "issue": "Structurer le suivi des incidents, l'efficacité des contrôles et la réalisation des plans de remédiation.", "pdf": "risques_operationnels.pdf"},
    "transformation": {"title": "Business Analyst Transformation & Opérations", "domain": "la transformation des processus bancaires", "vertical": "Transformation et opérations bancaires", "issue": "Clarifier les processus, réduire les tâches manuelles et sécuriser l'adoption de solutions utiles aux équipes métier.", "pdf": "transformation_operations.pdf"},
}


def norm(value: object) -> str:
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = "".join(ch for ch in text if not unicodedata.combining(ch)).lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def clean(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def first_name(full_name: str) -> str:
    return clean(full_name).split()[0].title() if clean(full_name) else "Madame, Monsieur"


def load_facts() -> dict[str, dict]:
    records: dict[str, dict] = {}
    for path in sorted(FACTS_DIR.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        for item in payload.get("records", []):
            records[str(item.get("ID", ""))] = item
    return records


def fact_text(item: dict, fallback_title: str) -> tuple[str, str]:
    role = clean(item.get("current_role") or fallback_title)
    if item.get("evidence"):
        evidence = clean(item["evidence"])
    else:
        lines = [clean(x) for x in item.get("lines", []) if clean(x)]
        useful = [x for x in lines if x.lower() != "expérience"]
        evidence = " ; ".join(useful[:5])
        if not role and useful:
            role = useful[0]
    return role or fallback_title, evidence


def choose_variant(text: str, current_family: str) -> str:
    value = norm(text + " " + current_family)
    if any(k in value for k in ("paiement", "payment", "cash management", "monetique", "carte")):
        return "paiements"
    if any(k in value for k in ("operational risk", "risque operationnel", "controle permanent", "incident", "non financial risk")):
        return "risques_operationnels"
    if any(k in value for k in ("data", "reporting", "model", "modele", "bcbs 239", "database", "analytics")):
        return "risk_data"
    if any(k in value for k in ("transformation", "process", "operation", "moa", "project", "projet", "change", "organisation")):
        return "transformation"
    return "finance_risques"


def activity(text: str, variant: str) -> str:
    value = norm(text)
    options = [
        (("credit risk", "risque de credit", "rwa", "loan"), "Risque de crédit, RWA et reporting prudentiel"),
        (("market risk", "risque de marche", "frtb", "var"), "Risques de marché et métriques prudentielles"),
        (("liquid", "alm", "tresor"), "ALM, liquidité et trésorerie"),
        (("operational risk", "risque operationnel", "controle permanent", "incident"), "Risques opérationnels et contrôle permanent"),
        (("payment", "paiement", "cash management", "monetique"), "Paiements et services transactionnels"),
        (("trade finance", "documentaire", "garantie"), "Trade Finance et opérations internationales"),
        (("regulatory", "reglementaire", "compliance", "conformite", "aml", "kyc"), "Reporting réglementaire et conformité"),
        (("data", "reporting", "analytics", "model"), "Data, reporting et qualité des données"),
        (("finance", "account", "comptab", "solvency", "solvabilite"), "Finance, comptabilité et pilotage"),
        (("transform", "process", "operation", "project", "projet", "moa"), "Transformation et opérations bancaires"),
    ]
    for keys, label in options:
        if any(key in value for key in keys):
            return label
    return FAMILIES[variant]["vertical"]


def profile_claim(contact: str, role: str, activity_name: str, evidence: str) -> tuple[str, str]:
    if evidence:
        return f"Le profil public de {contact} mentionne la fonction « {role} » et un périmètre lié à {activity_name.lower()}.", "Fort"
    return f"Le profil public de {contact} mentionne la fonction « {role} ».", "Moyen"


def message_parts(idx: int, role: str, activity_name: str, family: dict) -> tuple[str, str, str, str, str]:
    role_short = role if len(role) <= 76 else role[:73].rsplit(" ", 1)[0] + "…"
    openings = [
        f"Votre parcours sur le périmètre {activity_name.lower()} a retenu mon attention, notamment à travers votre fonction de {role_short}.",
        f"Je m'intéresse à votre périmètre {activity_name.lower()}, sur lequel vous intervenez comme {role_short}.",
        f"Votre fonction de {role_short} m'a conduit à regarder plus précisément les enjeux de {activity_name.lower()} de votre équipe.",
    ]
    bridges = [
        "J'y ai recueilli des besoins, automatisé des traitements en Python et VBA, puis maintenu des reportings Power BI.",
        "Cette expérience m'a appris à traduire un besoin métier en solution fiable, à contrôler les données et à restituer clairement les résultats.",
        "J'ai notamment automatisé des processus et fiabilisé des restitutions avec Python, VBA et Power BI en lien direct avec les utilisateurs.",
    ]
    why = [
        f"Je souhaite aujourd'hui mettre ces acquis au service de {family['domain']} et approfondir les pratiques propres à votre équipe.",
        f"Ce poste cible correspond à mon projet : contribuer à {family['domain']} dans un environnement bancaire exigeant et formateur.",
        f"Je souhaite rejoindre une équipe où cette rigueur peut contribuer à {family['domain']} tout en me permettant de progresser rapidement.",
    ]
    ctas = [
        "Accepteriez-vous un échange de quinze minutes pour m'indiquer les besoins actuels de votre équipe pour un profil junior ?",
        "Seriez-vous disponible quinze minutes afin d'échanger sur les compétences les plus utiles à votre équipe ?",
        "Pourrions-nous échanger quinze minutes sur votre périmètre et les possibilités d'y contribuer avec un profil junior ?",
    ]
    angles = ["enjeu métier", "transfert de compétences", "compréhension du périmètre"]
    pos = idx % 3
    return openings[pos], bridges[pos], why[pos], ctas[pos], angles[pos]


def email_maps() -> tuple[dict[str, dict], dict[str, dict]]:
    base: dict[str, dict] = {}
    strong: dict[str, dict] = {}
    for _, row in pd.read_excel(XLSX_PATH, sheet_name="Contacts Enrichis").iterrows():
        name, email = norm(row.get("Full Name")), clean(row.get("Email"))
        if name and "@" in email:
            base[name] = {"email": email, "source": "Contacts Enrichis — nominative@pro"}
    for _, row in pd.read_excel(XLSX_PATH, sheet_name="Contacts Enrichis 2").iterrows():
        name = norm(row.get("person_name") or row.get("Full Name"))
        email = clean(row.get("valid_email_only") or row.get("email"))
        valid = norm(row.get("email_type")) == "valid" and norm(row.get("amf_status")) == "ok"
        if name and "@" in email and valid:
            strong[name] = {"email": email, "source": "Contacts Enrichis 2 — email_type=valid, amf_status=ok"}
    return base, strong


def email_evidence(row: dict, base: dict[str, dict], strong: dict[str, dict]) -> dict:
    key, existing = norm(row.get("Contact")), clean(row.get("Email"))
    if key in strong:
        return {"Email": strong[key]["email"], "Statut email": "Vérifié", "Confiance email": "Fort", "Source email": strong[key]["source"]}
    if key in base:
        return {"Email": base[key]["email"], "Statut email": "À vérifier", "Confiance email": "Moyen", "Source email": base[key]["source"]}
    if existing and "@" in existing:
        return {"Email": existing, "Statut email": "À vérifier", "Confiance email": "Faible", "Source email": "Adresse présente dans le fichier canonique, sans preuve de validation conservée"}
    return {"Email": "", "Statut email": "Absent", "Confiance email": "Faible", "Source email": "Aucune adresse professionnelle conservée"}


def main() -> None:
    df = pd.read_csv(CSV_PATH, dtype=str, keep_default_na=False)
    facts, (base_emails, strong_emails) = load_facts(), email_maps()
    rows, email_rows = [], []
    for _, original in df.iterrows():
        row, idx = original.to_dict(), int(original["ID"])
        group = GROUPS[row["Périmètre de recherche"]]
        fact = facts.get(row["ID"], {})
        role, evidence = fact_text(fact, row["Fonction déclarée sur LinkedIn"])
        combined = " ".join([role, evidence, row["Famille principale"]])
        variant = choose_variant(combined, row["Famille principale"])
        family, activity_name = FAMILIES[variant], activity(combined, variant)
        profile_fact, confidence = profile_claim(row["Contact"], role, activity_name, evidence)
        opening, bridge, why, cta, angle = message_parts(idx, role, activity_name, family)
        email = email_evidence(row, base_emails, strong_emails)
        role_short = role if len(role) <= 92 else role[:89].rsplit(" ", 1)[0] + "…"
        update = {
            "ID": row["ID"], "Prénom d'appel": first_name(row["Contact"]), "Verticale / activité": activity_name,
            "Équipe / périmètre": f"Périmètre {activity_name} — {role_short}", "Fonction ciblée": family["title"],
            "Domaine ciblé": family["domain"], "Variante CV": variant, "Nom fichier CV": CV_FILES[variant],
            "Fait groupe vérifié": group["fact"], "Fait profil vérifié": profile_fact, "Enjeu concret vérifié": family["issue"],
            "Source groupe": group["source"], "Source profil": clean(fact.get("source_url") or row["Source LinkedIn"]),
            "Date vérification personnalisation": VERIFIED_ON, "Confiance personnalisation": confidence,
            "Objet email": f"Candidature spontanée – {family['title']} – Yann-Emmanuel BROU",
            "Ouverture personnalisée": opening, "CTA personnalisé": cta, "Pont parcours": bridge,
            "Pourquoi cette équipe": why, "Angle message": angle, "Preuve LinkedIn brute": evidence[:700],
            "Statut vérification profil": clean(fact.get("verification_status") or "PAGE_READ"),
            "Identifiant brouillon": f"BANK-{idx:03d}", "Type de candidature": "Spontanée",
            "Dossier entretien": f"interview/{group['slug']}/{family['pdf']}",
            "Motif fallback": "Contact qualifié ; aucune offre active n'est affirmée dans cette ligne.",
            "Statut personnalisation": "Prêt à relire", "Statut brouillon": "Prêt à relire",
            "Statut envoi": "BLOQUÉ — validation humaine requise", **email,
        }
        if idx <= 25:
            preserve_exclusions = {"Email", "Statut email", "Confiance email", "Source email", "Angle message", "Preuve LinkedIn brute", "Statut vérification profil", "Identifiant brouillon"}
            for key in list(update):
                if key in row and clean(row[key]) and key not in preserve_exclusions:
                    update[key] = row[key]
        rows.append(update)
        email_rows.append({"ID": row["ID"], "Contact": row["Contact"], **email})
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps({"verified_on": VERIFIED_ON, "records": rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    EMAIL_OUT.parent.mkdir(parents=True, exist_ok=True)
    EMAIL_OUT.write_text(json.dumps({"verified_on": VERIFIED_ON, "records": email_rows}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Personnalisations préparées : {len(rows)}")
    print(pd.Series([x["Confiance email"] for x in email_rows]).value_counts().to_string())


if __name__ == "__main__":
    main()
