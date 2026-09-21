from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(18, 43, 70)
TEAL = RGBColor(0, 119, 128)
GRAY = RGBColor(80, 88, 98)
LIGHT = "EAF2F4"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=70, start=100, bottom=70, end=100):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_page(doc, top=1.05, bottom=1.0, left=1.25, right=1.25):
    section = doc.sections[0]
    section.page_height = Cm(29.7)
    section.page_width = Cm(21)
    section.top_margin = Cm(top)
    section.bottom_margin = Cm(bottom)
    section.left_margin = Cm(left)
    section.right_margin = Cm(right)
    section.header_distance = Cm(0.45)
    section.footer_distance = Cm(0.45)


def base_styles(doc, font_size=8.4):
    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(font_size)
    normal.font.color.rgb = GRAY
    normal.paragraph_format.space_after = Pt(1.5)
    normal.paragraph_format.line_spacing = 1.0
    for name in ("Title", "Subtitle", "Heading 1", "Heading 2"):
        style = doc.styles[name]
        style.font.name = "Aptos Display"
        style.font.color.rgb = NAVY


def add_rule(paragraph, color="007780", size="12"):
    p_pr = paragraph._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    borders.append(bottom)
    p_pr.append(borders)


def section_heading(cell, text):
    p = cell.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(text.upper())
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(9.4)
    r.font.color.rgb = TEAL
    add_rule(p, color="88C5CA", size="6")
    return p


def add_bullet(cell, text, size=7.8):
    p = cell.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Cm(0.32)
    p.paragraph_format.first_line_indent = Cm(-0.2)
    p.paragraph_format.space_after = Pt(0.8)
    p.paragraph_format.line_spacing = 0.95
    r = p.add_run(text)
    r.font.size = Pt(size)
    return p


def add_role(cell, role, company, dates, location=None):
    p = cell.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run(role)
    r.bold = True
    r.font.size = Pt(8.3)
    r.font.color.rgb = NAVY
    r = p.add_run(f" — {company}")
    r.bold = True
    r.font.size = Pt(8.1)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0.5)
    r = p2.add_run(dates + (f" · {location}" if location else ""))
    r.italic = True
    r.font.size = Pt(7.2)
    r.font.color.rgb = TEAL


def build_cv():
    doc = Document()
    set_page(doc, top=0.65, bottom=0.65, left=0.8, right=0.8)
    base_styles(doc, 7.8)

    head = doc.add_table(rows=1, cols=2)
    head.autofit = False
    head.columns[0].width = Cm(12.8)
    head.columns[1].width = Cm(6.1)
    head_cell, contact_cell = head.rows[0].cells
    for c in head.rows[0].cells:
        set_cell_shading(c, "122B46")
        set_cell_margins(c, top=90, start=170, bottom=90, end=170)
        c.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER

    p = head_cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(1)
    r = p.add_run("YANN-EMMANUEL BROU")
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(17)
    r.font.color.rgb = RGBColor(255, 255, 255)
    p = head_cell.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("ANALYSE DÉCISIONNELLE  |  TRANSFORMATION BI")
    r.bold = True
    r.font.size = Pt(9.6)
    r.font.color.rgb = RGBColor(135, 220, 224)

    p = contact_cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(0)
    for i, line in enumerate([
        "Nanterre, Île-de-France",
        "+33 7 63 74 88 36",
        "yann.brou222@outlook.com",
        "LinkedIn : Yann-Emmanuel Brou",
    ]):
        if i:
            p.add_run("\n")
        r = p.add_run(line)
        r.font.size = Pt(7.2)
        r.font.color.rgb = RGBColor(255, 255, 255)

    intro = doc.add_paragraph()
    intro.paragraph_format.space_before = Pt(4)
    intro.paragraph_format.space_after = Pt(4)
    intro.paragraph_format.left_indent = Cm(0.15)
    intro.paragraph_format.right_indent = Cm(0.15)
    intro.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    text = (
        "Ingénieur ECE orienté data et aide à la décision, j’articule compréhension métier, "
        "requêtage SQL, automatisation Python et restitution Power BI. Chez Safran, j’ai "
        "transformé des flux hétérogènes (Outlook, PDF, bases de données, SAP) en indicateurs "
        "fiables et actionnables. Je souhaite contribuer à des études quantitatives, à la "
        "conception de tableaux de bord de bout en bout et à l’évolution des usages BI par l’IA générative."
    )
    r = intro.add_run(text)
    r.font.size = Pt(8.1)
    r.font.color.rgb = NAVY

    grid = doc.add_table(rows=1, cols=2)
    grid.autofit = False
    left, right = grid.rows[0].cells
    left.width = Cm(12.5)
    right.width = Cm(6.4)
    set_cell_margins(left, top=0, start=80, bottom=0, end=150)
    set_cell_margins(right, top=0, start=150, bottom=0, end=80)
    set_cell_shading(right, "F1F6F7")

    section_heading(left, "Expériences")
    add_role(left, "Data Analyst — alternance, équipe commerciale", "Safran Transmission Systems", "Oct. 2023 – Nov. 2025", "Colombes")
    add_bullet(left, "Conception de tableaux de bord Power BI pour piloter impayés, demandes d’intervention et réparations ; traduction des besoins métiers en indicateurs décisionnels.")
    add_bullet(left, "Automatisation de flux Outlook, PDF, bases de données et SAP avec Python, VBA et Linux ; fiabilisation des données et réduction des traitements manuels.")
    add_bullet(left, "Mise en place d’un traitement OCR générant environ 10 k€ d’économies ; contrôle de la qualité des résultats et documentation du processus.")
    add_bullet(left, "Accompagnement des utilisateurs et contribution à la gouvernance, aux risques et à la conformité des solutions déployées.")
    add_bullet(left, "3e sur 19 équipes à un challenge interne : assistant fondé sur un LLM pour faciliter l’accès à l’information métier.")

    add_role(left, "Président-fondateur — automatisation et agents IA", "Technfirms", "Oct. 2025 – Sept. 2026", "Île-de-France")
    add_bullet(left, "Prototypage d’agents IA avec ChatGPT, Claude et l’API OpenAI ; cadrage de cas d’usage et restitution d’études de marché.")
    add_bullet(left, "Conception de parcours vocaux avec Vapi et intégration d’automatisations orientées usages métiers.")

    add_role(left, "Ambassadeur étudiant", "ECE", "2022 – 2025", "Paris")
    add_bullet(left, "Présentation de l’école, animation d’événements et échanges avec candidats et familles.")

    add_role(left, "Assistant commercial", "OMNES Education", "2022", "Paris")
    add_bullet(left, "Qualification de contacts et appui aux actions commerciales.")

    section_heading(left, "Formation")
    add_role(left, "Diplôme d’ingénieur — systèmes d’information et data", "ECE", "Sept. 2022 – Avr. 2026", "Paris")
    add_bullet(left, "Semestre académique à Londres ; projets en analyse de données, systèmes d’information et développement.")
    p = left.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("Cycle préparatoire — ESIGELEC  |  Baccalauréat scientifique")
    r.font.size = Pt(7.5)

    section_heading(right, "Compétences clés")
    for label, body in [
        ("Analyse & décision", "Études quantitatives, analyse des besoins, KPI, data visualisation, aide à la décision"),
        ("Data & code", "Python, SQL, DAX, Power Query, VBA, Excel, OCR"),
        ("BI & systèmes", "Power BI, SAP, SharePoint, Power Automate, Power Apps"),
        ("IA générative", "API OpenAI, ChatGPT, Claude, prototypage d’agents, LLM"),
        ("Méthodes", "Modélisation de données, automatisation, documentation, qualité et gouvernance"),
    ]:
        p = right.add_paragraph()
        p.paragraph_format.space_before = Pt(1.5)
        p.paragraph_format.space_after = Pt(0.5)
        r = p.add_run(label)
        r.bold = True
        r.font.color.rgb = NAVY
        r.font.size = Pt(7.7)
        p = right.add_paragraph(body)
        p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.line_spacing = 0.95
        p.runs[0].font.size = Pt(7.4)

    section_heading(right, "Langues")
    p = right.add_paragraph("Français — langue maternelle\nAnglais — B2, TOEIC 800")
    p.paragraph_format.space_after = Pt(2)
    for r in p.runs:
        r.font.size = Pt(7.5)

    section_heading(right, "Atouts pour le poste")
    for text in [
        "Double lecture métier et technique",
        "Dashboards conçus de bout en bout",
        "Automatisation Python et SQL",
        "Restitution claire aux utilisateurs",
        "Curiosité pour les usages GenAI en BI",
    ]:
        add_bullet(right, text, size=7.4)

    section_heading(right, "Disponibilité")
    p = right.add_paragraph("Immédiate · CDI")
    p.runs[0].bold = True
    p.runs[0].font.color.rgb = TEAL

    foot = doc.sections[0].footer.paragraphs[0]
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = foot.add_run("Candidature ciblée · Société Générale · Réf. 25000NB2")
    r.font.size = Pt(6.5)
    r.font.color.rgb = GRAY

    path = OUT / "CV_Yann_Emmanuel_Brou_Analyse_Decisionnelle_BI.docx"
    doc.save(path)
    return path


def build_letter():
    doc = Document()
    set_page(doc, top=1.3, bottom=1.25, left=1.8, right=1.8)
    base_styles(doc, 10.1)

    header = doc.add_table(rows=1, cols=2)
    header.autofit = False
    header.columns[0].width = Cm(10.0)
    header.columns[1].width = Cm(7.4)
    a, b = header.rows[0].cells
    for c in header.rows[0].cells:
        set_cell_margins(c, top=80, start=120, bottom=80, end=120)
    p = a.paragraphs[0]
    r = p.add_run("YANN-EMMANUEL BROU")
    r.bold = True
    r.font.name = "Aptos Display"
    r.font.size = Pt(16)
    r.font.color.rgb = NAVY
    p = a.add_paragraph("Ingénieur data & systèmes d’information")
    p.runs[0].font.size = Pt(9)
    p.runs[0].font.color.rgb = TEAL
    p = b.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("Nanterre, Île-de-France\n+33 7 63 74 88 36\nyann.brou222@outlook.com")
    r.font.size = Pt(8.5)
    r.font.color.rgb = GRAY

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(15)
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("Société Générale")
    r.bold = True
    r.font.color.rgb = NAVY
    p = doc.add_paragraph("Direction Data & IA — Banque de détail France\nLa Défense")
    p.paragraph_format.space_after = Pt(10)

    p = doc.add_paragraph("Nanterre, le 11 septembre 2026")
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(13)

    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(13)
    r = p.add_run("Objet : Candidature — Data Analyst advanced / Data Scientist business (réf. 25000NB2)")
    r.bold = True
    r.font.color.rgb = NAVY
    add_rule(p, color="007780", size="8")

    p = doc.add_paragraph("Madame, Monsieur,")
    p.paragraph_format.space_after = Pt(9)

    paragraphs = [
        (
            "Je souhaite rejoindre le datalab de la Direction Data & IA de Société Générale pour contribuer à "
            "l’analyse décisionnelle au service de la Banque de détail France. Votre besoin associe études "
            "quantitatives, compréhension des comportements clients, conception de tableaux de bord de bout en "
            "bout et transformation de la BI par l’IA générative. Cette articulation entre exigence analytique, "
            "impact métier et innovation correspond précisément à la trajectoire que je souhaite poursuivre."
        ),
        (
            "Ingénieur ECE orienté data et systèmes d’information, j’ai développé chez Safran une pratique "
            "concrète de la donnée au contact des équipes commerciales. J’ai automatisé avec Python et VBA des "
            "flux issus d’Outlook, de PDF, de bases de données et de SAP, puis conçu des tableaux de bord Power BI "
            "pour piloter les impayés, les demandes d’intervention et les réparations. Un traitement OCR a généré "
            "environ 10 k€ d’économies. J’ai également accompagné les utilisateurs et obtenu la 3e place sur 19 "
            "équipes lors d’un challenge interne consacré à un assistant fondé sur un LLM."
        ),
        (
            "Je pourrais ainsi mobiliser Python, SQL et Power BI pour produire des analyses fiables, transformer "
            "les besoins métiers en indicateurs actionnables et prototyper des usages simples de l’IA générative "
            "dans les parcours BI. Ma capacité à relier données, processus et utilisateurs me permettrait de "
            "contribuer rapidement, tout en approfondissant les enjeux propres aux données bancaires et aux "
            "segmentations clients. Je serais heureux de vous rencontrer afin d’échanger sur les priorités du "
            "datalab et sur la contribution que je pourrais apporter à vos équipes."
        ),
    ]
    for text in paragraphs:
        p = doc.add_paragraph(text)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(9)
        p.paragraph_format.line_spacing = 1.08

    p = doc.add_paragraph("Je vous prie d’agréer, Madame, Monsieur, l’expression de mes salutations distinguées.")
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(16)

    p = doc.add_paragraph()
    r = p.add_run("Yann-Emmanuel Brou")
    r.bold = True
    r.font.size = Pt(11)
    r.font.color.rgb = NAVY

    foot = doc.sections[0].footer.paragraphs[0]
    foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = foot.add_run("Candidature personnalisée · Réf. 25000NB2")
    r.font.size = Pt(7)
    r.font.color.rgb = GRAY

    path = OUT / "Lettre_Yann_Emmanuel_Brou_Societe_Generale_25000NB2.docx"
    doc.save(path)
    return path


if __name__ == "__main__":
    print(build_cv())
    print(build_letter())
