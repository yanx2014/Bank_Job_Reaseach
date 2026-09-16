from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


OUT = Path(__file__).resolve().parent / "deliverables" / "credit_agricole_2026_113412"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(18, 43, 70)
TEAL = RGBColor(0, 112, 120)
GRAY = RGBColor(70, 78, 88)


def set_page(doc, top, bottom, left, right):
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21)
    section.top_margin = Cm(top)
    section.bottom_margin = Cm(bottom)
    section.left_margin = Cm(left)
    section.right_margin = Cm(right)
    section.header_distance = Cm(0.45)
    section.footer_distance = Cm(0.45)


def set_defaults(doc, size=9.0):
    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(size)
    normal.font.color.rgb = GRAY
    normal.paragraph_format.space_after = Pt(1.4)
    normal.paragraph_format.line_spacing = 1.0

    for style_name in ("Title", "Subtitle", "Heading 1", "Heading 2"):
        style = doc.styles[style_name]
        style.font.name = "Aptos Display"
        style.font.color.rgb = NAVY


def add_bottom_rule(paragraph, color="007078", size="8"):
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    p_pr.append(borders)


def section_title(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text.upper())
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(9.6)
    r.font.color.rgb = TEAL
    add_bottom_rule(p, color="82BFC2", size="5")


def add_role(doc, role, company, dates, location=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(role)
    r.bold = True
    r.font.size = Pt(9.1)
    r.font.color.rgb = NAVY
    r = p.add_run(f" — {company}")
    r.bold = True
    r.font.size = Pt(9.0)
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0.4)
    r = p.add_run(dates + (f" · {location}" if location else ""))
    r.italic = True
    r.font.size = Pt(7.8)
    r.font.color.rgb = TEAL


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Cm(0.42)
    p.paragraph_format.first_line_indent = Cm(-0.22)
    p.paragraph_format.space_after = Pt(0.7)
    p.paragraph_format.line_spacing = 0.98
    p.add_run(text)


def add_info_line(doc, label, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run(label)
    r.bold = True
    r.font.color.rgb = NAVY
    p.add_run(text)


def add_metadata(doc, title, subject):
    doc.core_properties.title = title
    doc.core_properties.subject = subject
    doc.core_properties.author = "Yann-Emmanuel Brou"
    settings = doc.settings.element
    lang = settings.find(qn("w:themeFontLang"))
    if lang is None:
        lang = OxmlElement("w:themeFontLang")
        settings.append(lang)
    lang.set(qn("w:val"), "fr-FR")


def build_cv():
    doc = Document()
    set_page(doc, top=0.7, bottom=0.65, left=1.15, right=1.15)
    set_defaults(doc, size=8.45)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("YANN-EMMANUEL BROU")
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(18)
    r.font.color.rgb = NAVY

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("BUSINESS ANALYST  |  PILOTAGE OPÉRATIONNEL & AUTOMATISATION")
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = TEAL

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(
        "Nanterre, Île-de-France  ·  +33 7 63 74 88 36  ·  "
        "yann.brou222@outlook.com  ·  LinkedIn : Yann-Emmanuel Brou"
    )
    r.font.size = Pt(7.7)
    r.font.color.rgb = GRAY
    add_bottom_rule(p, color="007078", size="9")

    intro = doc.add_paragraph()
    intro.paragraph_format.space_before = Pt(3)
    intro.paragraph_format.space_after = Pt(3)
    intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    r = intro.add_run(
        "Ingénieur informatique diplômé de l’ECE Paris, j’associe analyse des besoins, "
        "fiabilisation des données et automatisation de processus. Chez Safran, j’ai transformé "
        "des flux issus d’Outlook, de PDF, de bases de données et de SAP en traitements et "
        "indicateurs utiles aux équipes métier. Je souhaite mettre cette expérience industrielle "
        "transférable au service du pilotage opérationnel et de l’amélioration continue."
    )
    r.font.size = Pt(8.55)
    r.font.color.rgb = NAVY

    section_title(doc, "Expériences professionnelles")
    add_role(doc, "Responsable stratégie — entrepreneur individuel", "Technfirms", "Oct. 2025 – Sept. 2026", "Île-de-France")
    add_bullet(doc, "Structuré une étude de marché, une offre et des profils clients prioritaires afin d’orienter les décisions commerciales.")
    add_bullet(doc, "Prototypé des agents IA et des automatisations métier : génération de sites, assistant vocal Vapi, qualification de signaux et agent de prise de contact.")

    add_role(doc, "Data Analyst — alternance, équipe commerciale", "Safran Transmission Systems", "Oct. 2023 – Sept. 2025", "Colombes")
    add_bullet(doc, "Analysé les besoins métiers et conçu des tableaux de bord Power BI pour le suivi des impayés, des demandes d’intervention et des réparations.")
    add_bullet(doc, "Automatisé des flux Outlook, PDF, bases de données et SAP avec Python, VBA et Linux, en réduisant les traitements manuels.")
    add_bullet(doc, "Contrôlé et fiabilisé des données multi-sources ; documenté les traitements et accompagné les utilisateurs dans leur appropriation.")
    add_bullet(doc, "Étudié et mis en œuvre un traitement OCR, puis suivi la qualité des résultats et les points d’amélioration du processus.")

    add_role(doc, "Ambassadeur étudiant", "ECE", "2022 – 2025", "Paris")
    add_bullet(doc, "Présenté l’école, animé des événements et répondu avec clarté aux questions des candidats et de leurs familles.")

    add_role(doc, "Assistant commercial", "OMNES Education", "2022", "Paris")
    add_bullet(doc, "Qualifié des contacts, suivi leurs demandes et appuyé les actions de l’équipe commerciale.")

    section_title(doc, "Formation")
    add_role(doc, "Diplôme d’ingénieur — informatique, systèmes d’information et data", "ECE Paris", "2022 – 2026", "Paris")
    add_bullet(doc, "Semestre académique à Londres ; projets en analyse de données, systèmes d’information et développement.")
    add_info_line(doc, "Formation antérieure  ·  ", "Cycle préparatoire — ESIGELEC ; baccalauréat scientifique")

    section_title(doc, "Compétences")
    add_info_line(doc, "Pilotage & méthodes  ·  ", "Analyse des besoins, amélioration de processus, suivi d’indicateurs, coordination transverse, documentation, accompagnement des utilisateurs")
    add_info_line(doc, "Data & automatisation  ·  ", "Python, SQL, Power BI, DAX, Power Query, Excel, VBA, Power Automate, OCR")
    add_info_line(doc, "Systèmes  ·  ", "SAP, SharePoint, Outlook, PDF, Linux")
    add_info_line(doc, "Langues  ·  ", "Français — langue maternelle ; anglais — B2, TOEIC 800")
    add_info_line(doc, "Centres d’intérêt  ·  ", "Football, Jeux de société")

    foot = doc.sections[0].footer.paragraphs[0]
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = foot.add_run("Candidature ciblée · Crédit Agricole CIB · Réf. 2026-113412")
    r.font.size = Pt(6.5)
    r.font.color.rgb = GRAY

    add_metadata(
        doc,
        "CV Yann-Emmanuel Brou — Pilotage opérationnel et automatisation",
        "Candidature Crédit Agricole CIB — Référence 2026-113412",
    )
    path = OUT / "CV_Yann_Emmanuel_Brou_Credit_Agricole_2026-113412.docx"
    doc.save(path)
    return path


def build_letter():
    doc = Document()
    set_page(doc, top=1.25, bottom=1.15, left=1.75, right=1.75)
    set_defaults(doc, size=10.0)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("YANN-EMMANUEL BROU")
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(16)
    r.font.color.rgb = NAVY
    p = doc.add_paragraph("Ingénieur informatique — data, processus et automatisation")
    p.paragraph_format.space_after = Pt(1)
    p.runs[0].font.size = Pt(9)
    p.runs[0].font.color.rgb = TEAL
    p = doc.add_paragraph(
        "Nanterre, Île-de-France · +33 7 63 74 88 36 · yann.brou222@outlook.com"
    )
    p.paragraph_format.space_after = Pt(8)
    p.runs[0].font.size = Pt(8.5)
    add_bottom_rule(p, color="007078", size="8")

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("Crédit Agricole CIB")
    r.bold = True
    r.font.color.rgb = NAVY
    p = doc.add_paragraph("Global Markets Division — COO Office\nCASH COO Transversal Team\nMontrouge")
    p.paragraph_format.space_after = Pt(7)

    p = doc.add_paragraph("Nanterre, le 16 septembre 2026")
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(8)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(9)
    r = p.add_run(
        "Objet : Candidature — Analyste COO – Pilotage Opérationnel & Réglementaire CASH — "
        "Yann-Emmanuel BROU\nRéférence : 2026-113412"
    )
    r.bold = True
    r.font.size = Pt(9.2)
    r.font.color.rgb = NAVY
    add_bottom_rule(p, color="007078", size="6")

    p = doc.add_paragraph("Madame, Monsieur,")
    p.paragraph_format.space_after = Pt(8)

    paragraphs = [
        (
            "Au sein de Global Markets Division, la CASH COO Transversal Team accompagne le management "
            "dans la mise en œuvre des règles et procédures, le pilotage des risques opérationnels et "
            "réglementaires ainsi que l’optimisation des processus. Le poste relie les équipes de vente, "
            "de trading, d’opérations et de conformité autour d’enjeux concrets : préparer les instances, "
            "suivre les plans d’action et améliorer la fiabilité du support apporté à CASH et à ses clients. "
            "Cette dimension transversale et opérationnelle donne un rôle direct à l’analyse et à l’amélioration continue."
        ),
        (
            "Ingénieur informatique diplômé de l’ECE Paris, j’ai développé chez Safran une expérience de "
            "terrain en analyse de besoins, fiabilisation des données et automatisation. Dans un environnement "
            "industriel exigeant, j’ai conçu des tableaux de bord Power BI pour suivre les impayés, les demandes "
            "d’intervention et les réparations. J’ai également automatisé avec Python et VBA des flux issus "
            "d’Outlook, de PDF, de bases de données et de SAP. Ces projets m’ont appris à travailler avec des "
            "interlocuteurs métier, à documenter les traitements, à contrôler la qualité des résultats et à "
            "accompagner les utilisateurs lors de la mise en place de nouvelles solutions."
        ),
        (
            "Je mettrai ces acquis au service du suivi opérationnel de CASH : structurer des indicateurs et des "
            "plans d’action, préparer des supports clairs, identifier les tâches automatisables et coordonner les "
            "contributions des parties prenantes. Ma formation technique et mon expérience des processus me "
            "permettront de contribuer rapidement sur les volets data, organisation et amélioration continue, "
            "tout en approfondissant le cadre propre aux activités de marché et à leurs exigences réglementaires. "
            "Je vous propose un échange de quinze minutes pour discuter des priorités de l’équipe et de la contribution "
            "que je peux apporter."
        ),
    ]
    for text in paragraphs:
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(8)
        p.paragraph_format.line_spacing = 1.05

    p = doc.add_paragraph(
        "Je vous prie d’agréer, Madame, Monsieur, l’expression de mes salutations distinguées."
    )
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(12)

    p = doc.add_paragraph()
    r = p.add_run("Yann-Emmanuel Brou")
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = NAVY

    foot = doc.sections[0].footer.paragraphs[0]
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = foot.add_run("Candidature personnalisée · Crédit Agricole CIB · Réf. 2026-113412")
    r.font.size = Pt(7)
    r.font.color.rgb = GRAY

    add_metadata(
        doc,
        "Lettre de motivation Yann-Emmanuel Brou — Crédit Agricole CIB",
        "Analyste COO — Pilotage Opérationnel & Réglementaire CASH — 2026-113412",
    )
    path = OUT / "Lettre_Yann_Emmanuel_Brou_Credit_Agricole_2026-113412.docx"
    doc.save(path)
    return path


if __name__ == "__main__":
    print(build_cv())
    print(build_letter())
