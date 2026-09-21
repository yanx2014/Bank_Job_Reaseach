#!/usr/bin/env python3
"""Génère 25 dossiers d'entretien : 5 périmètres × 5 familles."""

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
OUT = ROOT / "interview"
GROUPS = {
    "bnp_paribas": ("BNP PARIBAS", "https://group.bnpparibas/"),
    "natixis_cib": ("NATIXIS CIB", "https://natixis.groupebpce.com/"),
    "bpce_hors_natixis": ("GROUPE BPCE HORS NATIXIS CIB", "https://www.groupebpce.com/le-groupe/profil/"),
    "credit_agricole": ("GROUPE CRÉDIT AGRICOLE", "https://www.credit-agricole.com/notre-groupe/decouvrir-le-groupe-credit-agricole"),
    "societe_generale": ("SOCIÉTÉ GÉNÉRALE", "https://www.societegenerale.com/fr"),
}
COMPANY_QUESTIONS = [
    ("Pourquoi souhaitez-vous rejoindre cette banque et ce périmètre ?", "Relier le modèle et les métiers du groupe à l'activité exacte de l'équipe, puis au projet de transition vers les opérations bancaires et le risque. Citer une source officielle vérifiée, sans réciter des chiffres."),
    ("Que comprenez-vous de notre organisation et de nos métiers ?", "Présenter brièvement le groupe, l'entité du contact et la verticale ciblée. Montrer les interactions probables avec Finance, Risques, Data, IT ou Opérations, puis demander confirmation."),
    ("Pourquoi une candidature spontanée auprès de notre équipe ?", "Expliquer que le profil du responsable révèle un périmètre cohérent avec les compétences métier-data. Ne pas affirmer qu'un poste est ouvert ; proposer un échange pour comprendre les besoins."),
]
FAMILIES = {
    "finance_risques.pdf": ("Business Analyst Finance & Risques", "Finance, ALM-trésorerie, contrôle et interfaces Risk IT", [
        ("Comment fiabiliser un besoin Finance ou Risque avant le développement ?", "Identifier utilisateurs et décideur, décrire le processus, formaliser règles et exceptions, définir critères d'acceptation, valider des cas représentatifs et tracer les arbitrages."),
        ("Que contrôlez-vous avant de diffuser un reporting de risque ?", "Périmètre, date d'arrêté, complétude, rapprochements, règles de calcul, variations inhabituelles, piste d'audit et validation du propriétaire métier."),
        ("Comment gérer un désaccord entre Finance et IT sur une règle ?", "Revenir à l'objectif et au risque couvert, documenter les interprétations, tester des cas réels, mesurer l'impact et faire décider le bon propriétaire."),
        ("Pourquoi votre profil d'ingénieur est-il pertinent ?", "Je sais recueillir un besoin, automatiser de façon contrôlée, analyser des écarts et rendre un résultat compréhensible. Je compléterai rapidement les connaissances bancaires du périmètre."),
    ]),
    "paiements.pdf": ("Business Analyst Paiements", "Moyens de paiement, parcours client, incidents et conformité opérationnelle", [
        ("Comment analyser un taux anormal de rejets de paiement ?", "Segmenter par canal, instrument, pays, heure et code retour ; vérifier les données ; isoler la rupture ; coordonner métier, IT et prestataire ; suivre le retour à la normale."),
        ("Quels indicateurs suivriez-vous sur un parcours de paiement ?", "Taux d'autorisation, abandons, latence, disponibilité, rejets, fraude, chargebacks, réclamations, délais de résolution et coût par transaction."),
        ("Comment concilier fluidité client et maîtrise du risque ?", "Segmenter le risque, appliquer des contrôles proportionnés, mesurer les faux positifs et la friction, prévoir une reprise manuelle et suivre les incidents."),
        ("Comment préparer une recette fonctionnelle ?", "Couvrir scénarios nominaux, rejets, doublons, annulations, remboursements, délais, limites et indisponibilités, avec données attendues et critères d'acceptation."),
    ]),
    "risk_data.pdf": ("Risk Data Analyst", "Qualité de données, reporting risques, crédit et modèles", [
        ("Comment valider les sorties d'un modèle de risque ?", "Contrôler données d'entrée et populations, comparer à une référence, analyser stabilité et dérive, tester les limites, documenter les écarts et définir des alertes."),
        ("Comment diagnostiquer une requête SQL trop lente ?", "Lire le plan d'exécution, réduire les données tôt, vérifier jointures et cardinalités, examiner index et partitions, puis contrôler l'identité des résultats."),
        ("Comment traiter une anomalie de qualité de données ?", "Qualifier l'impact, remonter à la source, reproduire, identifier le propriétaire, corriger ou contourner, documenter et surveiller la non-récurrence."),
        ("Quels indicateurs suivre pour une initiative d'IA ?", "Valeur métier, erreurs, faux positifs, temps gagné, coût, latence, incidents, dérive et taux de reprise humaine, avec seuils et responsables."),
    ]),
    "risques_operationnels.pdf": ("Risques opérationnels", "Incidents, contrôles, qualité des processus et plans d'action", [
        ("Comment qualifier un incident opérationnel ?", "Décrire événement, processus, date, impacts, clients, cause probable, contrôles existants, actions immédiates, propriétaire et échéance. Séparer faits et hypothèses."),
        ("Comment vérifier l'efficacité d'un contrôle ?", "Relier le contrôle au risque, tester conception et exécution, échantillonner des preuves, mesurer les exceptions et suivre les remédiations."),
        ("Un KPI reste vert mais les incidents augmentent : que faites-vous ?", "Questionner définition, seuil, fréquence et qualité des données ; segmenter les incidents ; rechercher un décalage ; proposer un indicateur avancé."),
        ("Comment présenter un risque à un manager non technique ?", "Commencer par l'impact et la décision attendue, quantifier prudemment, montrer tendances et scénarios, puis proposer options, responsable et délai."),
    ]),
    "transformation_operations.pdf": ("Transformation des opérations bancaires", "Processus, conduite du changement, automatisation et amélioration continue", [
        ("Comment cartographier un processus avant de l'automatiser ?", "Définir début et fin, acteurs, entrées, sorties, systèmes, décisions, exceptions, volumes, délais et contrôles, puis mesurer le point de départ."),
        ("Quels processus ne faut-il pas automatiser immédiatement ?", "Un processus instable, rare, mal documenté, sans propriétaire, dominé par les exceptions ou porteur d'un risque non maîtrisé."),
        ("Comment mesurer le succès d'une transformation ?", "Comparer délais, erreurs, reprises manuelles, coûts, satisfaction, incidents et respect des contrôles avant/après ; mesurer aussi l'adoption."),
        ("Comment votre expérience Safran se transpose-t-elle ?", "J'ai recueilli des besoins, automatisé avec Python/VBA, maintenu des Power BI et travaillé avec les métiers. Rigueur, traçabilité et coordination sont transférables."),
    ]),
}
BNP_REPORTED = [
    ("Quelles qualités font un bon Business Analyst ?", "Écoute métier, reformulation, rigueur sur les données, priorisation, traçabilité et communication. Illustrer avec Safran."),
    ("Présentez votre CV et vos aspirations.", "Fil conducteur : ECE Paris, Safran à l'interface métier-data, Technfirms et projet ciblé vers les opérations bancaires et le risque."),
]

def fonts():
    regular = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    bold = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")
    if regular.exists() and bold.exists():
        pdfmetrics.registerFont(TTFont("BankRegular", str(regular)))
        pdfmetrics.registerFont(TTFont("BankBold", str(bold)))
        return "BankRegular", "BankBold"
    return "Helvetica", "Helvetica-Bold"

def build(path, group, official, title, scope, family):
    regular, bold = fonts()
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm, topMargin=15*mm, bottomMargin=15*mm)
    styles = getSampleStyleSheet()
    title_s = ParagraphStyle("T", parent=styles["Title"], fontName=bold, fontSize=17, leading=21, textColor=colors.black, alignment=TA_LEFT, spaceAfter=5*mm)
    h = ParagraphStyle("H", parent=styles["Heading2"], fontName=bold, fontSize=10.2, leading=13, spaceBefore=3.5*mm, spaceAfter=1*mm)
    body = ParagraphStyle("B", parent=styles["BodyText"], fontName=regular, fontSize=8.8, leading=12.5, textColor=colors.black, spaceAfter=2.2*mm)
    tag = ParagraphStyle("Tag", parent=body, fontName=bold, fontSize=7.2, leading=9, textColor=colors.HexColor("#444444"), spaceAfter=0.8*mm)
    story = [Paragraph(f"{group} — {title}", title_s), Paragraph(f"<b>Périmètre :</b> {scope}", body), Paragraph("Le contrôle documentaire n'a pas identifié de série publique suffisamment fiable pour ce couple exact banque–métier. Les questions sont donc signalées comme secours, sauf les questions BNP explicitement marquées comme rapportées.", body), Spacer(1, 1*mm), Paragraph("Questions sur l'entreprise", h)]
    for question, answer in COMPANY_QUESTIONS:
        story += [Paragraph(question, h), Paragraph("Secours entreprise", tag), Paragraph(f"<b>Trame :</b> {answer}", body), Paragraph(f"Source de préparation : {official}", tag)]
    story += [Paragraph("Questions sur le poste", h)]
    if path.parent.name == "bnp_paribas":
        for question, answer in BNP_REPORTED:
            story += [Paragraph(question, h), Paragraph("Rapportée — BNP Paribas / Analyst", tag), Paragraph(f"<b>Trame :</b> {answer}", body), Paragraph("Source : https://www.interviewquery.com/guides/bnp-paribas-data-analyst", tag)]
    for question, answer in FAMILIES[family][2]:
        story += [Paragraph(question, h), Paragraph("Secours métier", tag), Paragraph(f"<b>Trame :</b> {answer}", body), Paragraph("Source : cadre général du métier ; à adapter à l'offre et à l'équipe.", tag)]
    story += [PageBreak(), Paragraph("Préparation personnelle", title_s), Paragraph("<b>Exemples à préparer :</b><br/>1. Safran — recueil d'un besoin métier et critères de réussite.<br/>2. Safran — automatisation Python/VBA et contrôle des résultats.<br/>3. Safran — création et maintenance de Power BI sur les impayés, demandes d'intervention et réparations.<br/>4. Technfirms — étude de marché, structuration d'une offre et développement d'agents IA.", body), Paragraph("<b>Questions à poser :</b><br/>• Quelles priorités occuperont la personne durant les six premiers mois ?<br/>• Quelles équipes sont les principales parties prenantes ?<br/>• Comment mesurez-vous la qualité des données ou du processus ?<br/>• Quelle marge d'apprentissage est prévue pour un profil junior ?", body), Paragraph(f"Recherche vérifiée le 10 septembre 2026. Source officielle : {official}", tag)]
    doc.build(story)

def main():
    count = 0
    for slug, (group, official) in GROUPS.items():
        directory = OUT / slug
        directory.mkdir(parents=True, exist_ok=True)
        for filename, (title, scope, _) in FAMILIES.items():
            build(directory / filename, group, official, title, scope, filename)
            count += 1
    print(f"PDF générés : {count}")

if __name__ == "__main__":
    main()
