"""Extract canonical Resume facts locally; diagnostics never print form values."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path


def rows_from_pdf(path):
    import pdfplumber
    with pdfplumber.open(path) as pdf:
        if len(pdf.pages) != 1:
            raise ValueError("canonical_resume_layout_changed")
        words = pdf.pages[0].extract_words(x_tolerance=1, extra_attrs=["fontname", "size"])
    rows = []
    for word in sorted(words, key=lambda word: (round(word["top"], 1), word["x0"])):
        row = next((row for row in rows if abs(row["top"] - word["top"]) < 2), None)
        if row is None:
            row = {"top": word["top"], "words": []}
            rows.append(row)
        row["words"].append(word)
    for row in rows:
        row["words"].sort(key=lambda word: word["x0"])
        row["text"] = re.sub(r"\s+([,;:.])", r"\1", " ".join(word["text"] for word in row["words"]))
    return rows


def diagnostic(rows, employers):
    sections = ("EXPERIENCE", "PROFESSIONAL EXPERIENCE", "WORK EXPERIENCE", "EDUCATION", "SKILLS", "LANGUAGES", "CERTIFICATIONS", "INTERESTS")
    result = []
    for index, row in enumerate(rows):
        text = row["text"]
        result.append({
            "row": index, "top": round(row["top"], 1), "length": len(text),
            "section": text.upper() if text.upper() in sections else None,
            "employer_indexes": [i for i, employer in enumerate(employers) if employer.casefold() in text.casefold()],
            "bold_words": sum(any(marker in word["fontname"].casefold() for marker in ("bold", "semibold")) for word in row["words"]),
            "word_count": len(row["words"]),
            "font_sizes": sorted({round(word["size"], 1) for word in row["words"]}),
            "year_tokens": len(re.findall(r"\b20\d{2}\b", text)),
            "pipes": text.count("|"), "commas": text.count(","),
            "bullet": text.startswith(("•", "-", "▪", "●")),
            "gaps": [i for i, (left, right) in enumerate(zip(row["words"], row["words"][1:])) if right["x0"] - left["x1"] > 30],
        })
    return result


MONTH_NAMES = ("jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec")
MONTH_RE = r"(Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"


def parse_dates(text):
    months = list(re.finditer(MONTH_RE, text, re.I))
    years = re.findall(r"\b20\d{2}\b", text)
    if len(months) != 2 or len(years) not in {1, 2}:
        raise ValueError("resume_date_format_unclassified")
    numbers = [MONTH_NAMES.index(match.group(1).casefold()[:3]) + 1 for match in months]
    if len(years) == 1:
        if numbers[1] < numbers[0]:
            raise ValueError("resume_shared_year_ambiguous")
        years = years * 2
    if (int(years[1]), numbers[1]) < (int(years[0]), numbers[0]):
        raise ValueError("resume_dates_reversed")
    return [(str(month).zfill(2), year) for month, year in zip(numbers, years, strict=True)]


def split_header(row):
    words = row["words"]
    gaps = [i for i, (left, right) in enumerate(zip(words, words[1:])) if right["x0"] - left["x1"] > 30]
    if len(gaps) != 1:
        raise ValueError("resume_header_columns_unclassified")
    offset = gaps[0] + 1
    return " ".join(word["text"] for word in words[:offset]), " ".join(word["text"] for word in words[offset:])


TITLE_POLICY = "explicit_title_ats_v1"


def job_title_before_comma(title):
    """User rule for both French and English CVs: no added qualification."""
    result = re.split(r"[,|]", title, maxsplit=1)[0].strip()
    if not result:
        raise ValueError("resume_title_prefix_missing")
    return result


def extract_experience(rows, employers, language="en"):
    sections = {"en": ("PROFESSIONAL EXPERIENCE", "SKILLS"),
                "fr": ("EXPÉRIENCES PROFESSIONNELLES", "COMPÉTENCES")}
    start_label, end_label = sections[language]
    start = next(i for i, row in enumerate(rows) if row["text"].upper() == start_label)
    end = next(i for i, row in enumerate(rows) if i > start and row["text"].upper() == end_label)
    headings = []
    for index in range(start + 1, end):
        matches = [employer for employer in employers if employer.casefold() in rows[index]["text"].casefold()]
        if matches:
            if len(matches) != 1:
                raise ValueError("resume_employer_header_ambiguous")
            headings.append((index, matches[0]))
    if len(headings) != len(employers) or len({employer for _, employer in headings}) != len(employers):
        raise ValueError("resume_employer_count_changed")
    records = []
    for position, (index, employer) in enumerate(headings):
        left, date_text = split_header(rows[index])
        if language == "fr":
            for french, english in (("janv.", "Jan."), ("févr.", "Feb."), ("mars", "Mar."),
                    ("avr.", "Apr."), ("mai", "May"), ("juin", "Jun."), ("juil.", "Jul."),
                    ("août", "Aug."), ("sept.", "Sep."), ("oct.", "Oct."),
                    ("nov.", "Nov."), ("déc.", "Dec.")):
                date_text = date_text.replace(french, english)
        dates = parse_dates(date_text)
        match = re.search(re.escape(employer), left, re.I)
        if match is None:
            raise ValueError("resume_employer_column_changed")
        company = left[match.start():match.end()]
        location = left[match.end():].strip(" ,")
        stop = headings[position + 1][0] if position + 1 < len(headings) else end
        if match.start() == 0 and index + 1 == stop:
            inline = left[match.end():].strip(" ,").rsplit(",", 1)
            if len(inline) != 2:
                raise ValueError("resume_inline_title_location_unclassified")
            title, location = (part.strip() for part in inline)
            description = ""
        elif match.start() == 0:
            if index + 1 >= stop or rows[index + 1]["top"] - rows[index]["top"] > 20:
                raise ValueError("resume_title_line_missing")
            title = rows[index + 1]["text"].strip()
            body = rows[index + 2:stop]
            paragraphs = []
            for line_index, line in enumerate(body):
                if (line_index and line["top"] - body[line_index - 1]["top"] < 15
                        and not line["text"].startswith(("–", "−", "•", "- "))):
                    previous = paragraphs[-1]
                    # Remove only a layout hyphen at a wrapped word boundary.
                    paragraphs[-1] = (previous[:-1] + line["text"].strip()
                        if previous.endswith("-") else previous + " " + line["text"].strip())
                else:
                    paragraphs.append(line["text"].strip())
            description = "\n".join(paragraphs)
        else:
            title = left[:match.start()].strip(" ,")
            if index + 1 != stop:
                raise ValueError("resume_inline_entry_has_unclassified_description")
            description = ""
        title_full = title
        title = job_title_before_comma(title_full)
        if not location:
            raise ValueError("resume_title_or_location_missing")
        records.append({"company": company, "title": title, "title_full": title_full, "location": location,
                        "description": description, "start": dates[0], "end": dates[1],
                        "source_header_row": index})
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnose", action="store_true")
    parser.add_argument("--extract", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    profile = json.loads((root / "profile/job_application/candidate_profile.json").read_text(encoding="utf-8"))
    resume = root / "recherche_emploi/cv/pdf/Resume_Yann-Emmanuel_BROU.pdf"
    rows = rows_from_pdf(resume)
    if args.diagnose:
        print(json.dumps(diagnostic(rows, profile["answers"]["employment.employers"]["value"])))
    if args.extract:
        try:
            records = extract_experience(rows, profile["ats_employers"])
        except ValueError as exc:
            print(str(exc))
            return 1
        output = root / "runtime/private/cdpq_resume_experience.json"
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps({"source_kind": "canonical_resume_pdf",
                                      "title_policy": TITLE_POLICY,
                                      "source_sha256": hashlib.sha256(resume.read_bytes()).hexdigest(),
                                      "records": records}, ensure_ascii=False, indent=2), encoding="utf-8")
        print(json.dumps({"records_extracted": len(records), "locations_extracted": sum(bool(record["location"]) for record in records),
                          "descriptions_present_in_resume": sum(bool(record["description"]) for record in records),
                          "titles_before_first_comma": True, "personal_values_printed": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
