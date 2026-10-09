import os
from pathlib import Path

# Archived source retained for historical provenance, never an active generator.
raise RuntimeError("Archived CV variants: use the validated canonical FR/EN PDFs; generation is disabled")

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[2]
BLACK = RGBColor(0, 0, 0)

VARIANTS = {
    "paiements": {
        "title": "BUSINESS ANALYST  |  OPÉRATIONS BANCAIRES ET PAIEMENTS",
        "profile": (
            "Ingénieur informatique diplômé de l’ECE Paris, souhaitant contribuer à la transformation des opérations bancaires et des paiements. "
            "Mon expérience chez Safran m’a appris à comprendre les besoins métier, à fiabiliser le reporting et à automatiser des processus avec Python, VBA et Power BI. "
            "Je recherche aujourd’hui un poste de Business Analyst dans un environnement exigeant où je pourrai contribuer aux flux, aux contrôles et à la coordination entre les équipes métier et IT."
        ),
        "filename": "CV_Yann_Emmanuel_Brou_Business_Analyst_Paiements.pdf",
    },
    "risques_operationnels": {
        "title": "ANALYSTE  |  RISQUES OPÉRATIONNELS ET CONTRÔLE PERMANENT",
        "profile": (
            "Ingénieur informatique diplômé de l’ECE Paris, souhaitant mettre mes compétences en data et en automatisation au service de la maîtrise des risques opérationnels et du contrôle permanent. "
            "Chez Safran, j’ai automatisé des processus, développé des indicateurs de suivi et contribué à des sujets de gouvernance, de risque et de conformité. "
            "Je recherche aujourd’hui un poste d’analyste dans un environnement exigeant où je pourrai renforcer la fiabilité des contrôles et prendre progressivement des responsabilités."
        ),
        "filename": "CV_Yann_Emmanuel_Brou_Risques_Operationnels.pdf",
    },
    "finance_risques": {
        "title": "BUSINESS ANALYST  |  FINANCE ET GESTION DES RISQUES",
        "profile": (
            "Ingénieur informatique diplômé de l’ECE Paris, souhaitant travailler sur des projets à l’interface de la finance, des risques et des systèmes d’information. "
            "Mon expérience chez Safran m’a appris à comprendre les besoins métier, à fiabiliser les données et à transformer des processus manuels en solutions concrètes. "
            "Je recherche aujourd’hui un poste de Business Analyst Finance et Risques où je pourrai apprendre, contribuer et prendre progressivement des responsabilités."
        ),
        "filename": "CV_Yann_Emmanuel_Brou_Business_Analyst_Finance_Risques.pdf",
    },
    "risk_data": {
        "title": "RISK DATA ANALYST  |  REPORTING RISQUES ET AUTOMATISATION",
        "profile": (
            "Ingénieur informatique diplômé de l’ECE Paris, souhaitant contribuer à la fiabilisation et à l’exploitation des données de risque. "
            "Chez Safran, j’ai automatisé des traitements de données avec Python et VBA, développé des tableaux de bord Power BI et produit des indicateurs utiles aux équipes métier. "
            "Je recherche aujourd’hui un poste de Risk Data Analyst où je pourrai améliorer la qualité du reporting, les contrôles et la prise de décision."
        ),
        "filename": "CV_Yann_Emmanuel_Brou_Risk_Data_Analyst.pdf",
    },
    "transformation": {
        "title": "BUSINESS ANALYST  |  TRANSFORMATION DES OPÉRATIONS BANCAIRES",
        "profile": (
            "Ingénieur informatique diplômé de l’ECE Paris, souhaitant contribuer à la transformation des opérations bancaires. "
            "Mon expérience chez Safran m’a appris à recueillir les besoins métier, à automatiser des processus et à accompagner les utilisateurs dans la mise en place de solutions concrètes et fiables. "
            "Je recherche aujourd’hui un poste de Business Analyst où je pourrai améliorer les processus et faciliter la collaboration entre les équipes métier, data et IT."
        ),
        "filename": "CV_Yann_Emmanuel_Brou_Transformation_Operations_Bancaires.pdf",
    },
}

VARIANT_KEY = os.environ.get("CV_VARIANT", "finance_risques")
if VARIANT_KEY not in VARIANTS:
    raise SystemExit(f"Variante inconnue: {VARIANT_KEY}")
VARIANT = VARIANTS[VARIANT_KEY]
PDF_DIR = ROOT / "cv/pdf"
DOCX_DIR = ROOT / "build/docx"
OUT = DOCX_DIR / VARIANT["filename"].replace(".pdf", ".docx")


def set_cell_margins(cell, top=0, start=0, bottom=0, end=0):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for side, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        el = tc_mar.find(qn(f"w:{side}"))
        if el is None:
            el = OxmlElement(f"w:{side}")
            tc_mar.append(el)
        el.set(qn("w:w"), str(value))
        el.set(qn("w:type"), "dxa")


def keep_with_next(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()
    if p_pr.find(qn("w:keepNext")) is None:
        p_pr.append(OxmlElement("w:keepNext"))


def cant_split(paragraph):
    p_pr = paragraph._p.get_or_add_pPr()
    if p_pr.find(qn("w:cantSplit")) is None:
        p_pr.append(OxmlElement("w:cantSplit"))


def set_bottom_border(paragraph, color="000000", size="8", space="2"):
    p_pr = paragraph._p.get_or_add_pPr()
    borders = p_pr.find(qn("w:pBdr"))
    if borders is None:
        borders = OxmlElement("w:pBdr")
        p_pr.append(borders)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), space)
    bottom.set(qn("w:color"), color)
    borders.append(bottom)


def section_heading(text, before=8, after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(before + 2.5)
    p.paragraph_format.space_after = Pt(after + 2.5)
    keep_with_next(p)
    set_bottom_border(p)
    r = p.add_run(text.upper())
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(10.3)
    r.font.color.rgb = BLACK


def role_header(company, title, dates, location=None, top_space=5.5):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.columns[0].width = Cm(14.7)
    table.columns[1].width = Cm(3.6)
    left, right = table.rows[0].cells
    for cell in (left, right):
        set_cell_margins(cell)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    p = left.paragraphs[0]
    p.paragraph_format.space_before = Pt(top_space + 3.5)
    p.paragraph_format.space_after = Pt(0.5)
    keep_with_next(p)
    r = p.add_run(company.upper())
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(9.4)
    r.font.color.rgb = BLACK

    p = right.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_before = Pt(top_space + 3.5)
    p.paragraph_format.space_after = Pt(0.5)
    keep_with_next(p)
    r = p.add_run(dates)
    r.bold = True
    r.font.name = "Arial"
    r.font.size = Pt(8.9)
    r.font.color.rgb = BLACK

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(4.8)
    keep_with_next(p)
    r = p.add_run(title)
    r.bold = True
    r.font.size = Pt(9.1)
    if location:
        r = p.add_run(f"  |  {location}")
        r.italic = True
        r.font.size = Pt(8.7)
    return table


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Cm(0.42)
    p.paragraph_format.first_line_indent = Cm(-0.31)
    p.paragraph_format.right_indent = Cm(0.05)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3.2)
    p.paragraph_format.line_spacing = 1.07
    cant_split(p)
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(8.9)


def info_line(label, value, after=3.0):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.04
    r = p.add_run(label)
    r.bold = True
    r.font.size = Pt(8.9)
    r = p.add_run(value)
    r.font.size = Pt(8.9)


doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(0.9)
section.bottom_margin = Cm(0.8)
section.left_margin = Cm(1.25)
section.right_margin = Cm(1.25)
section.header_distance = Cm(0.25)
section.footer_distance = Cm(0.25)

normal = doc.styles["Normal"]
normal.font.name = "Arial"
normal.font.size = Pt(8.9)
normal.font.color.rgb = BLACK
normal.paragraph_format.space_after = Pt(0)
normal.paragraph_format.line_spacing = 1.05

for style_name in ("Title", "Heading 1", "Heading 2"):
    style = doc.styles[style_name]
    style.font.name = "Arial"
    style.font.color.rgb = BLACK

# Remove Word's built-in decorative border from the Title style.
title_p_pr = doc.styles["Title"].element.get_or_add_pPr()
title_border = title_p_pr.find(qn("w:pBdr"))
if title_border is not None:
    title_p_pr.remove(title_border)

p = doc.add_paragraph()
p.style = doc.styles["Title"]
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(0.8)
r = p.add_run("YANN-EMMANUEL BROU")
r.bold = True
r.font.name = "Arial"
r.font.size = Pt(18)
r.font.color.rgb = BLACK

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2.5)
r = p.add_run(VARIANT["title"])
r.bold = True
r.font.name = "Arial"
r.font.size = Pt(9.8)
r.font.color.rgb = BLACK

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(1.2)
r = p.add_run("07 63 74 88 36  |  yann.brou222@outlook.com  |  Nanterre")
r.font.size = Pt(8.7)
r.font.color.rgb = BLACK

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(8)
r = p.add_run("linkedin.com/in/yann-emmanuel-brou-502a95186")
r.font.size = Pt(8.5)
r.font.color.rgb = BLACK

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(3)
p.paragraph_format.space_after = Pt(8)
p.paragraph_format.line_spacing = 1.16
r = p.add_run(VARIANT["profile"])
r.font.size = Pt(9.25)
r.font.color.rgb = BLACK

section_heading("Expérience professionnelle", before=5, after=2)

role_header("Technfirms", "Président-fondateur — Automatisation et agents IA", "Oct. 2025 – sept. 2026", "Île-de-France", top_space=4)
bullet("Développé des agents IA avec ChatGPT, Claude Code et l’API OpenAI pour structurer des informations, générer des sites web et automatiser des tâches métier.")
bullet("Conçu des assistants vocaux avec Vapi pour qualifier les demandes reçues par téléphone et enregistrer les informations utiles dans un CRM.")
bullet("Mené des études de marché et défini des offres sur l’IA, la génération de sites, le duty drawback et le sourcing entre la Chine et l’Europe.")

role_header("Safran Transmission Systems", "Data Analyst en alternance — Département commercial", "Oct. 2023 – nov. 2025", "Colombes", top_space=7)
bullet("Développé un outil OCR interne ayant évité 10 000 € de coûts externes et facilité le traitement de documents commerciaux.")
bullet("Automatisé des traitements de données issus d’Outlook, de PDF, de bases de données et de SAP avec Python, VBA et des tâches planifiées sous Linux.")
bullet("Créé et maintenu des tableaux de bord Power BI, notamment ceux dédiés au suivi des impayés, des demandes d’intervention et des réparations.")
bullet("Automatisé des processus avec Power Automate, Power Apps, SharePoint, Python et VBA ; accompagné les utilisateurs et contribué aux sujets de gouvernance, risque et conformité.")
bullet("Classé 3e sur 19 lors d’un challenge interne après la conception d’un assistant de recherche documentaire fondé sur une API LLM.")

role_header("ECE Paris", "Ambassadeur étudiant", "Oct. 2023 – juil. 2024", "Paris", top_space=7)
bullet("Représenté l’école lors d’événements et renseigné les visiteurs et futurs étudiants sur les formations.")

role_header("OMNES Education", "Assistant commercial", "Juil. – sept. 2023", "Paris", top_space=7)
bullet("Renseigné et accompagné des étudiants dans le choix de leur parcours, puis assuré le suivi de leurs demandes au sein du centre d’appels.")

section_heading("Formation", before=8, after=2)
role_header("ECE Paris", "Diplôme d’ingénieur en informatique — Systèmes d’information et cybersécurité", "Sept. 2022 – avr. 2026", "Paris", top_space=3)
role_header("OMNES Education London School", "Semestre international — Computer Engineering", "Janv. – avr. 2023", "Londres", top_space=4.5)
role_header("ESIGELEC", "Cycle préparatoire intégré — Top 10 % d’une promotion de 250 élèves", "2020 – 2022", "Rouen", top_space=4.5)
role_header("La Providence", "Baccalauréat scientifique — Spécialité physique-chimie", "2015 – 2020", "Amiens", top_space=4.5)

section_heading("Compétences", before=8, after=3)
info_line("Data et reporting  ", "Python, SQL, Power BI, DAX, Excel, VBA, Power Query, SAP, OCR")
info_line("Automatisation et IA  ", "ChatGPT, Claude Code, API OpenAI, Vapi, Power Automate, Power Apps, SharePoint, API REST")
info_line("Analyse métier  ", "Études de marché, analyse de processus, qualification des besoins")

section_heading("Informations complémentaires", before=7, after=3)
info_line("Qualités  ", "Autonomie, curiosité, organisation, travail d’équipe, communication, capacité d’analyse et de synthèse")
info_line("Langues  ", "Français langue maternelle ; anglais B2 — TOEIC 800")
info_line("Centres d’intérêt  ", "Basketball, football, course à pied, lecture, mangas, jeux de société")

doc.core_properties.title = f"CV Yann Emmanuel Brou {VARIANT['title'].title()}"
doc.core_properties.subject = f"Candidature {VARIANT['title'].title()}"
doc.core_properties.author = "Yann-Emmanuel Brou"

settings = doc.settings.element
lang = settings.find(qn("w:themeFontLang"))
if lang is None:
    lang = OxmlElement("w:themeFontLang")
    settings.append(lang)
lang.set(qn("w:val"), "fr-FR")

OUT.parent.mkdir(parents=True, exist_ok=True)
doc.save(OUT)
print(OUT)
