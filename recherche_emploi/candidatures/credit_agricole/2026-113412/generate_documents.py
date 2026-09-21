from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


OUT = Path(__file__).resolve().parent / "output" / "pdf" / "credit_agricole_2026_113412"
OUT.mkdir(parents=True, exist_ok=True)

CV_PATH = OUT / "CV_Yann_Emmanuel_Brou_Credit_Agricole_2026-113412.pdf"
LETTER_PATH = OUT / "Lettre_Yann_Emmanuel_Brou_Credit_Agricole_2026-113412.pdf"

BLACK = colors.HexColor("#111111")
GRAY = colors.HexColor("#333333")

LIBERATION_FONT_DIR = Path(
    "/opt/codex/runtimes/codex-primary-runtime/dependencies/native/"
    "libreoffice-headless/libreoffice/share/fonts/truetype"
)

pdfmetrics.registerFont(TTFont("FinanceSans", str(LIBERATION_FONT_DIR / "LiberationSans-Regular.ttf")))
pdfmetrics.registerFont(TTFont("FinanceSans-Bold", str(LIBERATION_FONT_DIR / "LiberationSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("FinanceSans-Italic", str(LIBERATION_FONT_DIR / "LiberationSans-Italic.ttf")))
pdfmetrics.registerFontFamily(
    "FinanceSans",
    normal="FinanceSans",
    bold="FinanceSans-Bold",
    italic="FinanceSans-Italic",
    boldItalic="FinanceSans-Bold",
)


def section_heading(text, styles):
    return [
        Spacer(1, 4.5),
        Paragraph(text.upper(), styles["Section"]),
        HRFlowable(width="100%", thickness=0.8, color=BLACK, spaceBefore=1.5, spaceAfter=5.2),
    ]


def role_header(company, dates, title, location, styles):
    head = Table(
        [[Paragraph(company.upper(), styles["Company"]), Paragraph(dates, styles["Date"]) ]],
        colWidths=[14.7 * cm, 3.8 * cm],
        hAlign="LEFT",
    )
    head.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return [
        head,
        Paragraph(f"<b>{title}</b>  |  <i>{location}</i>", styles["Role"]),
    ]


def bullet(text, styles):
    return Paragraph(f"• {text}", styles["BulletFinance"])


def info_line(label, text, styles):
    return Paragraph(f"<b>{label}</b>  {text}", styles["Info"])


def build_cv():
    doc = SimpleDocTemplate(
        str(CV_PATH),
        pagesize=A4,
        rightMargin=1.25 * cm,
        leftMargin=1.25 * cm,
        topMargin=0.9 * cm,
        bottomMargin=0.8 * cm,
        title="CV Yann-Emmanuel Brou - Pilotage opérationnel et processus",
        author="Yann-Emmanuel Brou",
        subject="Candidature Crédit Agricole CIB - Référence 2026-113412",
    )

    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            "NameFinance",
            fontName="FinanceSans-Bold",
            fontSize=18,
            leading=20.5,
            alignment=TA_CENTER,
            textColor=BLACK,
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            "TargetFinance",
            fontName="FinanceSans-Bold",
            fontSize=9.8,
            leading=11.2,
            alignment=TA_CENTER,
            textColor=BLACK,
            spaceAfter=2,
        )
    )
    styles.add(
        ParagraphStyle(
            "ContactFinance",
            fontName="FinanceSans",
            fontSize=8.7,
            leading=10.2,
            alignment=TA_CENTER,
            textColor=BLACK,
            spaceAfter=1,
        )
    )
    styles.add(
        ParagraphStyle(
            "ProfileFinance",
            fontName="FinanceSans",
            fontSize=9.25,
            leading=10.75,
            alignment=TA_JUSTIFY,
            textColor=BLACK,
            spaceBefore=6,
            spaceAfter=6,
        )
    )
    styles.add(
        ParagraphStyle(
            "Section",
            fontName="FinanceSans-Bold",
            fontSize=10.3,
            leading=11.5,
            textColor=BLACK,
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            "Company",
            fontName="FinanceSans-Bold",
            fontSize=9.4,
            leading=10.3,
            textColor=BLACK,
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            "Date",
            fontName="FinanceSans-Bold",
            fontSize=8.9,
            leading=10.3,
            alignment=TA_RIGHT,
            textColor=BLACK,
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            "Role",
            fontName="FinanceSans",
            fontSize=9.1,
            leading=10.4,
            textColor=BLACK,
            spaceAfter=2.8,
        )
    )
    styles.add(
        ParagraphStyle(
            "BulletFinance",
            fontName="FinanceSans",
            fontSize=8.9,
            leading=10.7,
            leftIndent=0.35 * cm,
            firstLineIndent=-0.25 * cm,
            rightIndent=0.05 * cm,
            textColor=BLACK,
            spaceAfter=3.2,
        )
    )
    styles.add(
        ParagraphStyle(
            "Info",
            fontName="FinanceSans",
            fontSize=8.9,
            leading=10.2,
            textColor=BLACK,
            spaceAfter=3,
        )
    )

    story = [
        Paragraph("YANN-EMMANUEL BROU", styles["NameFinance"]),
        Paragraph(
            "BUSINESS ANALYST &#160;|&#160; PILOTAGE OPÉRATIONNEL ET AMÉLIORATION DES PROCESSUS",
            styles["TargetFinance"],
        ),
        Paragraph(
            "07 63 74 88 36  |  yann.brou222@outlook.com  |  Nanterre",
            styles["ContactFinance"],
        ),
        Paragraph(
            "linkedin.com/in/yann-emmanuel-brou-502a95186",
            styles["ContactFinance"],
        ),
        Paragraph(
            "Ingénieur informatique diplômé de l’ECE Paris, orienté analyse des besoins, pilotage opérationnel et amélioration des processus. "
            "Chez Safran Transmission Systems, j’ai automatisé des traitements, fiabilisé des données et produit des indicateurs de suivi pour des équipes métier. "
            "Je souhaite mettre ces compétences transférables au service d’une fonction de Business Analyst au sein d’une banque de financement et d’investissement.",
            styles["ProfileFinance"],
        ),
    ]

    story += section_heading("Expérience professionnelle", styles)

    block = role_header(
        "Technfirms",
        "Oct. 2025 - sept. 2026",
        "Responsable stratégie - entrepreneur individuel",
        "Île-de-France",
        styles,
    )
    block += [
        bullet(
            "Mené des études de marché, défini des offres et ciblé des profils clients prioritaires afin d’orienter les décisions commerciales.",
            styles,
        ),
        bullet(
            "Prototypé des agents IA et des automatisations métier pour structurer l’information, qualifier des demandes et simplifier des tâches répétitives.",
            styles,
        ),
        bullet(
            "Conçu des parcours vocaux avec Vapi et relié les informations collectées aux outils de suivi métier.",
            styles,
        ),
        Spacer(1, 4.2),
    ]
    story.append(KeepTogether(block))

    block = role_header(
        "Safran Transmission Systems",
        "Oct. 2023 - sept. 2025",
        "Data Analyst en alternance - Département commercial",
        "Colombes",
        styles,
    )
    block += [
        bullet(
            "Analysé les besoins métier et conçu des tableaux de bord Power BI pour suivre les impayés, les demandes d’intervention et les réparations.",
            styles,
        ),
        bullet(
            "Automatisé avec Python et VBA des traitements issus d’Outlook, de PDF, de bases de données et de SAP, avec des tâches planifiées sous Linux.",
            styles,
        ),
        bullet(
            "Fiabilisé les données, documenté les traitements et accompagné les utilisateurs dans l’adoption de solutions Power Automate, Power Apps et SharePoint.",
            styles,
        ),
        bullet(
            "Développé un traitement OCR interne ayant évité environ 10 000 € de coûts externes et facilité le traitement de documents commerciaux.",
            styles,
        ),
        bullet(
            "Classé 3e sur 19 lors d’un challenge interne après la conception d’un assistant de recherche documentaire fondé sur une API LLM.",
            styles,
        ),
        Spacer(1, 4.2),
    ]
    story.append(KeepTogether(block))

    block = role_header(
        "ECE Paris",
        "Oct. 2023 - juil. 2024",
        "Ambassadeur étudiant",
        "Paris",
        styles,
    )
    block += [
        bullet(
            "Représenté l’école lors d’événements et renseigné les visiteurs et futurs étudiants sur les formations.",
            styles,
        ),
        Spacer(1, 4.2),
    ]
    story.append(KeepTogether(block))

    block = role_header(
        "OMNES Education",
        "Juil. - sept. 2023",
        "Assistant commercial",
        "Paris",
        styles,
    )
    block += [
        bullet(
            "Renseigné et accompagné des étudiants dans le choix de leur parcours, puis assuré le suivi de leurs demandes au sein du centre d’appels.",
            styles,
        )
    ]
    story.append(KeepTogether(block))

    story += section_heading("Formation", styles)
    block = role_header(
        "ECE Paris",
        "Sept. 2022 - avr. 2026",
        "Diplôme d’ingénieur en informatique - Systèmes d’information et cybersécurité",
        "Paris",
        styles,
    )
    story.append(KeepTogether(block))
    story.append(Spacer(1, 5.5))
    story.append(
        KeepTogether(
            role_header(
                "OMNES Education London School",
                "Janv. - avr. 2023",
                "Semestre international - Computer Engineering",
                "Londres",
                styles,
            )
        )
    )
    story.append(Spacer(1, 5.5))
    story.append(
        KeepTogether(
            role_header(
                "ESIGELEC",
                "2020 - 2022",
                "Cycle préparatoire intégré - Top 10 % d’une promotion de 250 élèves",
                "Rouen",
                styles,
            )
        )
    )
    story.append(Spacer(1, 5.5))
    story.append(
        KeepTogether(
            role_header(
                "La Providence",
                "2015 - 2020",
                "Baccalauréat scientifique - Spécialité physique-chimie",
                "Amiens",
                styles,
            )
        )
    )

    story += section_heading("Compétences", styles)
    story += [
        info_line(
            "Pilotage et processus",
            "Analyse des besoins, amélioration de processus, suivi d’indicateurs, documentation, accompagnement des utilisateurs",
            styles,
        ),
        info_line(
            "Data et reporting",
            "Python, SQL, Power BI, DAX, Excel, VBA, Power Query, SAP, OCR",
            styles,
        ),
        info_line(
            "Automatisation",
            "Power Automate, Power Apps, SharePoint, API OpenAI, Vapi, API REST",
            styles,
        ),
    ]

    story += section_heading("Informations complémentaires", styles)
    story += [
        info_line("Langues", "Français langue maternelle ; anglais B2 - TOEIC 800", styles),
        info_line("Centres d’intérêt", "Football, Jeux de société", styles),
    ]

    doc.build(story)


def build_letter():
    doc = SimpleDocTemplate(
        str(LETTER_PATH),
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.35 * cm,
        bottomMargin=1.25 * cm,
        title="Lettre de motivation Yann-Emmanuel Brou - Crédit Agricole CIB",
        author="Yann-Emmanuel Brou",
        subject="Analyste COO - Pilotage Opérationnel & Réglementaire CASH - 2026-113412",
    )

    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            "LetterName",
            fontName="FinanceSans-Bold",
            fontSize=15,
            leading=17,
            textColor=BLACK,
            spaceAfter=2,
        )
    )
    styles.add(
        ParagraphStyle(
            "LetterContact",
            fontName="FinanceSans",
            fontSize=9.2,
            leading=11.5,
            textColor=BLACK,
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            "LetterBody",
            fontName="FinanceSans",
            fontSize=10.25,
            leading=13.1,
            alignment=TA_JUSTIFY,
            textColor=BLACK,
            spaceAfter=9,
        )
    )
    styles.add(
        ParagraphStyle(
            "LetterLeft",
            fontName="FinanceSans",
            fontSize=10.2,
            leading=12.5,
            alignment=TA_LEFT,
            textColor=BLACK,
        )
    )
    styles.add(
        ParagraphStyle(
            "LetterRight",
            fontName="FinanceSans",
            fontSize=10.2,
            leading=12.5,
            alignment=TA_RIGHT,
            textColor=BLACK,
        )
    )
    styles.add(
        ParagraphStyle(
            "LetterObject",
            fontName="FinanceSans-Bold",
            fontSize=10.1,
            leading=12.2,
            textColor=BLACK,
            spaceAfter=11,
        )
    )

    header = Table(
        [
            [
                Paragraph(
                    "<b>YANN-EMMANUEL BROU</b><br/>Nanterre, Île-de-France<br/>07 63 74 88 36<br/>yann.brou222@outlook.com",
                    styles["LetterContact"],
                ),
                Paragraph(
                    "<b>Crédit Agricole CIB</b><br/>Global Markets Division - COO Office<br/>CASH COO Transversal Team<br/>Montrouge",
                    styles["LetterRight"],
                ),
            ]
        ],
        colWidths=[8.6 * cm, 8.8 * cm],
        hAlign="LEFT",
    )
    header.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )

    story = [
        header,
        Spacer(1, 17),
        Paragraph("Nanterre, le 16 septembre 2026", styles["LetterRight"]),
        Spacer(1, 13),
        Paragraph(
            "Objet : Candidature - Analyste COO - Pilotage Opérationnel &amp; Réglementaire CASH - Réf. 2026-113412",
            styles["LetterObject"],
        ),
        Paragraph("Madame, Monsieur,", styles["LetterLeft"]),
        Spacer(1, 9),
        Paragraph(
            "Crédit Agricole CIB réunit, au sein de sa Global Markets Division, les métiers qui accompagnent les entreprises et les institutions financières sur les marchés de capitaux. "
            "L’offre décrit une CASH COO Transversal Team placée au point de rencontre de la Vente, du Trading, des Opérations et de la Conformité. "
            "Son rôle — suivre les incidents, faire avancer les plans d’action et améliorer les processus — me paraît particulièrement concret : il donne au poste une vision d’ensemble et une utilité directe dans le fonctionnement quotidien des équipes.",
            styles["LetterBody"],
        ),
        Paragraph(
            "Chez Safran Transmission Systems, mon travail commençait souvent par un besoin métier à clarifier ou un traitement manuel à sécuriser. "
            "Je prenais le temps d’écouter les utilisateurs, de comprendre leurs contraintes, puis de construire et de documenter une solution simple et fiable. "
            "J’ai ainsi créé des tableaux de bord Power BI pour suivre les impayés et les demandes d’intervention, puis automatisé avec Python et VBA des traitements issus d’Outlook, de PDF, de bases de données et de SAP. "
            "Cette expérience m’a appris à être rigoureux dans l’analyse, patient face à un problème encore mal défini et clair lorsqu’il fallait expliquer une solution à des interlocuteurs non techniques.",
            styles["LetterBody"],
        ),
        Paragraph(
            "Au sein de votre équipe, je peux apporter cette manière de travailler : comprendre avant d’automatiser, vérifier les données, documenter les choix et tenir les parties prenantes informées. "
            "Elle me permettra de contribuer au suivi des incidents et des plans d’action, à la préparation de supports de comité et à l’identification des processus à améliorer. "
            "Je veux aujourd’hui appliquer ce réflexe aux activités CASH et approfondir la finance de marché ainsi que son cadre réglementaire avec le même sérieux.",
            styles["LetterBody"],
        ),
        Paragraph(
            "Je serai heureux de vous rencontrer pour vous présenter plus concrètement ma démarche et comprendre les priorités que vous confierez à la personne recrutée.",
            styles["LetterBody"],
        ),
        Paragraph(
            "Je vous prie d’agréer, Madame, Monsieur, l’expression de mes salutations distinguées.",
            styles["LetterLeft"],
        ),
        Spacer(1, 17),
        Paragraph("<b>Yann-Emmanuel Brou</b>", styles["LetterLeft"]),
    ]

    doc.build(story)


if __name__ == "__main__":
    build_cv()
    build_letter()
    print(CV_PATH)
    print(LETTER_PATH)
