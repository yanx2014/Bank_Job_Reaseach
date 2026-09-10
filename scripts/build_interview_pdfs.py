#!/usr/bin/env python3
"""Génère les dossiers d'entretien du pilote BNP Paribas."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "interview" / "bnp_paribas"

SOURCES = {
    "IQ": "https://www.interviewquery.com/guides/bnp-paribas-data-analyst",
    "DF": "https://dataford.io/questions/lists/bnp-paribas-data-analyst-questions",
    "BNP": "https://group.bnpparibas/",
    "PAY": "https://group.bnpparibas/nos-engagements/innovation/solutions-de-paiement",
}

COMMON = [
    ("Rapportée — BNP Paribas / Analyst", "Pourquoi souhaitez-vous rejoindre BNP Paribas et cette division ?", "Relier trois éléments : le caractère international et diversifié du Groupe ; l'activité précise de l'équipe ; mon passage de l'ingénierie et de la data vers les opérations bancaires et le risque. Éviter une réponse générique sur le prestige.", "IQ"),
    ("Rapportée — BNP Paribas / Analyst", "Quelles qualités font un bon Business Analyst ?", "Écoute métier, reformulation, rigueur sur les données, priorisation, traçabilité des décisions et communication entre équipes. Illustrer avec Safran : besoin métier, automatisation Python/VBA, puis restitution Power BI.", "IQ"),
    ("Rapportée — BNP Paribas / Analyst", "Présentez votre CV et vos aspirations.", "Fil conducteur : ECE Paris, deux ans chez Safran à l'interface métier-data, création de Technfirms et agents IA, puis projet ciblé vers les opérations bancaires et la gestion des risques. Conclure par l'envie d'apprendre et de prendre progressivement des responsabilités.", "IQ"),
    ("Rapportée — BNP Paribas / Analyst", "Parlez-nous d'une entreprise que vous suivez.", "Choisir une entreprise réellement suivie avant l'entretien. Présenter son modèle, un fait récent vérifié, un risque et un indicateur à surveiller. Réponse en 60 à 90 secondes, sans improviser de chiffre.", "IQ"),
]

FAMILIES = {
    "finance_risques.pdf": {
        "title": "Business Analyst Finance & Risques",
        "scope": "Finance, ALM-trésorerie, contrôle permanent et interfaces Risk IT.",
        "questions": [
            ("Secours métier — couple exact non trouvé", "Comment fiabiliseriez-vous un besoin métier avant de lancer le développement ?", "Identifier les utilisateurs et le décideur, décrire le processus actuel, formaliser règles et exceptions, définir critères d'acceptation, valider un jeu d'exemples et conserver la traçabilité des arbitrages.", "BNP"),
            ("Secours métier — couple exact non trouvé", "Que contrôlez-vous avant de diffuser un reporting de risque ?", "Périmètre et date d'arrêté, complétude, rapprochements avec la source, règles de calcul, seuils d'alerte, variations inhabituelles, piste d'audit et validation du propriétaire métier.", "BNP"),
            ("Secours métier — couple exact non trouvé", "Comment gérer un désaccord entre Finance et IT sur une règle ?", "Revenir à l'objectif et au risque couvert, documenter les deux interprétations, tester sur des cas réels, mesurer l'impact, faire décider le bon propriétaire et consigner la décision.", "BNP"),
            ("Secours métier — couple exact non trouvé", "Pourquoi votre profil d'ingénieur est-il pertinent en Finance/Risques ?", "Ma valeur n'est pas de prétendre être déjà expert bancaire : je sais structurer un besoin, automatiser de façon contrôlée, analyser des écarts et rendre un résultat compréhensible. Je compléterai rapidement les connaissances réglementaires du périmètre.", "BNP"),
        ],
    },
    "risk_data.pdf": {
        "title": "Risk Data Analyst",
        "scope": "Qualité de données, reporting risques, crédit et modèles.",
        "questions": [
            ("Récemment posée — BNP Paribas / Data Analyst", "Quelle différence entre clé primaire, clé étrangère et contrainte d'unicité ?", "La clé primaire identifie chaque ligne et interdit NULL ; la clé étrangère impose la cohérence avec une clé référencée ; l'unicité empêche les doublons sur une ou plusieurs colonnes. Donner un exemple client-compte-transaction.", "DF"),
            ("Récemment posée — BNP Paribas / Data Analyst", "Comment valider les sorties d'un modèle utilisé dans une décision de risque ?", "Contrôler données d'entrée et populations, comparer à une référence, analyser stabilité et dérive, tester cas limites, documenter les écarts, définir seuils d'alerte et obtenir une revue indépendante adaptée à la criticité.", "DF"),
            ("Récemment posée — BNP Paribas / Data Analyst", "Comment diagnostiquer une requête SQL de reporting trop lente ?", "Lire le plan d'exécution, réduire les données tôt, vérifier jointures et cardinalités, éviter calculs inutiles, examiner index et partitions, tester chaque changement et contrôler que le résultat reste identique.", "DF"),
            ("Récemment posée — BNP Paribas / Data Analyst", "Comment arbitrer des priorités contradictoires entre parties prenantes ?", "Clarifier impact, urgence, risque et dépendances ; proposer un ordre transparent ; faire valider l'arbitrage ; communiquer les conséquences et réviser selon les faits nouveaux.", "DF"),
            ("Récemment posée — BNP Paribas / Data Analyst", "Quels indicateurs choisir pour suivre une initiative d'IA ?", "Distinguer valeur métier, qualité du résultat, risque et exploitation : taux de traitement utile, erreurs, faux positifs, temps gagné, coût, latence, incidents, dérive et taux de reprise humaine.", "DF"),
        ],
    },
    "paiements.pdf": {
        "title": "Business Analyst Paiements",
        "scope": "Moyens de paiement, parcours client, incidents et conformité opérationnelle.",
        "questions": [
            ("Secours métier — couple exact non trouvé", "Comment analyser un taux anormal de rejets de paiement ?", "Segmenter par canal, instrument, pays, heure, version et code retour ; vérifier la qualité des données ; comparer à une période normale ; isoler la rupture ; coordonner métier, IT et prestataire ; suivre le retour à la normale.", "PAY"),
            ("Secours métier — couple exact non trouvé", "Quels indicateurs suivriez-vous sur un parcours de paiement ?", "Taux d'autorisation, abandons, latence, disponibilité, rejets par motif, fraude, chargebacks, réclamations, délais de résolution et coût par transaction, avec seuils et propriétaires.", "PAY"),
            ("Secours métier — couple exact non trouvé", "Comment concilier fluidité client et maîtrise du risque ?", "Segmenter le risque, appliquer les contrôles proportionnés, mesurer faux positifs et friction, prévoir une reprise manuelle, tester avant généralisation et suivre les incidents après mise en production.", "PAY"),
            ("Secours métier — couple exact non trouvé", "Comment préparer une recette fonctionnelle d'un nouveau moyen de paiement ?", "Construire les scénarios nominaux, rejets, doublons, annulations, remboursements, délais, limites et indisponibilités ; préciser données attendues, critères d'acceptation et preuves de test.", "PAY"),
        ],
    },
    "risques_operationnels.pdf": {
        "title": "Risques opérationnels",
        "scope": "Incidents, contrôles, qualité des processus et plans d'action.",
        "questions": [
            ("Secours métier — couple exact non trouvé", "Comment qualifieriez-vous un incident opérationnel ?", "Décrire événement, processus, date, impact financier et non financier, clients, cause probable, contrôles existants, actions immédiates, propriétaire et échéance. Distinguer faits, hypothèses et décision.", "BNP"),
            ("Secours métier — couple exact non trouvé", "Comment vérifier l'efficacité d'un contrôle ?", "Relier le contrôle au risque, tester conception et exécution, échantillonner des preuves, mesurer exceptions, examiner fréquence et indépendance, puis suivre les remédiations.", "BNP"),
            ("Secours métier — couple exact non trouvé", "Un KPI reste vert mais les incidents augmentent : que faites-vous ?", "Questionner définition, seuil, fréquence et qualité de données ; segmenter les incidents ; rechercher un décalage temporel ; proposer un indicateur avancé et faire valider la nouvelle gouvernance.", "BNP"),
            ("Secours métier — couple exact non trouvé", "Comment présenter un risque à un manager non technique ?", "Commencer par l'impact métier et la décision attendue, quantifier prudemment, montrer tendance et scénarios, expliquer les limites, puis proposer options, responsable et délai.", "BNP"),
        ],
    },
    "transformation_operations.pdf": {
        "title": "Transformation des opérations bancaires",
        "scope": "Processus, conduite du changement, automatisation et amélioration continue.",
        "questions": [
            ("Secours métier — couple exact non trouvé", "Comment cartographier un processus avant de l'automatiser ?", "Définir début et fin, acteurs, entrées/sorties, systèmes, décisions, exceptions, volumes, délais et contrôles. Mesurer le point de départ avant de choisir la solution.", "BNP"),
            ("Secours métier — couple exact non trouvé", "Quels processus ne faut-il pas automatiser immédiatement ?", "Un processus instable, rare, mal documenté, sans propriétaire, dominé par les exceptions ou porteur d'un risque non maîtrisé. Stabiliser et simplifier d'abord.", "BNP"),
            ("Secours métier — couple exact non trouvé", "Comment mesurer le succès d'une transformation ?", "Comparer délais, erreurs, reprises manuelles, coûts, satisfaction utilisateur, incidents et respect des contrôles avant/après ; prévoir l'adoption, la formation et la soutenabilité.", "BNP"),
            ("Secours métier — couple exact non trouvé", "Comment votre expérience Safran se transpose-t-elle aux opérations bancaires ?", "J'ai appris à recueillir le besoin, automatiser avec Python/VBA, maintenir des Power BI et restituer aux métiers. Le contexte change, mais rigueur, traçabilité et coordination restent directement transférables.", "BNP"),
        ],
    },
}


def register_fonts() -> tuple[str, str]:
    regular = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    bold = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    if regular.exists() and bold.exists():
        pdfmetrics.registerFont(TTFont("CVRegular", str(regular)))
        pdfmetrics.registerFont(TTFont("CVBold", str(bold)))
        return "CVRegular", "CVBold"
    return "Helvetica", "Helvetica-Bold"


def build(path: Path, title: str, scope: str, questions: list[tuple[str, str, str, str]]) -> None:
    regular, bold = register_fonts()
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=16*mm, bottomMargin=16*mm)
    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title2", parent=styles["Title"], fontName=bold, fontSize=18, leading=22, textColor=colors.black, alignment=TA_LEFT, spaceAfter=7*mm)
    h_style = ParagraphStyle("H", parent=styles["Heading2"], fontName=bold, fontSize=10.5, leading=14, textColor=colors.black, spaceBefore=4*mm, spaceAfter=1.5*mm)
    body = ParagraphStyle("Body2", parent=styles["BodyText"], fontName=regular, fontSize=9, leading=13, textColor=colors.black, spaceAfter=2.5*mm)
    tag = ParagraphStyle("Tag", parent=body, fontName=bold, fontSize=7.5, leading=10, textColor=colors.HexColor("#444444"), spaceAfter=1*mm)
    story = [Paragraph(f"BNP PARIBAS — {title}", title_style), Paragraph(f"<b>Périmètre :</b> {scope}", body), Paragraph("Ce dossier distingue les questions rapportées des questions de secours. Les réponses sont des trames à personnaliser, pas des textes à réciter.", body), Spacer(1, 2*mm)]
    for index, (kind, question, answer, source) in enumerate(COMMON + questions, start=1):
        story += [Paragraph(f"{index}. {question}", h_style), Paragraph(kind, tag), Paragraph(f"<b>Trame de réponse :</b> {answer}", body), Paragraph(f"Source : {SOURCES[source]}", tag)]
    story += [PageBreak(), Paragraph("Checklist avant entretien", title_style), Paragraph("• Vérifier l'activité exacte de l'équipe et l'intitulé du poste.<br/>• Préparer deux exemples STAR issus de Safran et un exemple Technfirms.<br/>• Réviser les concepts métier indiqués dans l'offre.<br/>• Préparer trois questions sur les priorités, les données et la réussite à six mois.<br/>• Ne jamais inventer un chiffre ou une réglementation.", body), Paragraph("Recherche vérifiée le 10 septembre 2026. Détail des sources : research/interviews/bnp_paribas_pilot.md", tag)]
    doc.build(story)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for filename, data in FAMILIES.items():
        build(OUT / filename, data["title"], data["scope"], data["questions"])
    print(f"PDF générés : {len(FAMILIES)}")


if __name__ == "__main__":
    main()
