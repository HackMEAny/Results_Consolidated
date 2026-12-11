#!/usr/bin/env python3
"""Extract and validate Term-1 EMBA grade sheets from PDFs into src/data/grades.json."""

from __future__ import annotations

import json
import os
import re
import statistics
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pdfplumber

PDF_DIR = Path("/home/ani/Documents/IIM_Bodhgaya/Classes/Term_1/EMBA BATCH-II,TERM-1 ,Gradesheet Pdf")
OUT_PATH = Path(__file__).resolve().parent.parent / "src" / "data" / "grades.json"

SUBJECT_META = {
    "Advanced Information Technology.pdf": ("ait", "Advanced Information Technology"),
    "Design Thinking.pdf": ("dt", "Design Thinking"),
    "MANEGERIAL ACCOUNTING.pdf": ("ma", "Managerial Accounting"),
    "Marketing Management 1.pdf": ("mm1", "Marketing Management 1"),
    "Microeconomics.pdf": ("micro", "Microeconomics"),
    "Organizational Behaviour.pdf": ("ob", "Organisational Behaviour"),
    "Statistics for Management.pdf": ("stats", "Statistics for Management"),
}

GRADE_NORMALIZE = {
    "A+": "A PLUS",
    "A PLUS": "A PLUS",
    "A": "A ONLY",
    "A ONLY": "A ONLY",
    "A-": "A MINUS",
    "A MINUS": "A MINUS",
    "B+": "B PLUS",
    "B PLUS": "B PLUS",
    "B": "B ONLY",
    "B ONLY": "B ONLY",
    "B-": "B MINUS",
    "B MINUS": "B MINUS",
    "C+": "C PLUS",
    "C PLUS": "C PLUS",
    "C": "C ONLY",
    "C ONLY": "C ONLY",
    "C-": "C MINUS",
    "C MINUS": "C MINUS",
    "D+": "D PLUS",
    "D PLUS": "D PLUS",
    "D": "D ONLY",
    "D ONLY": "D ONLY",
    "F": "FAIL",
    "FAIL": "FAIL",
    "W": "WITHDRAWN",
    "WITHDRAWN": "WITHDRAWN",
}


def clean_cell(val: Any) -> str:
    if val is None:
        return ""
    return re.sub(r"\s+", " ", str(val)).strip()


def normalize_grade(raw: str) -> str:
    g = clean_cell(raw).upper()
    return GRADE_NORMALIZE.get(g, g)


def parse_float(raw: str) -> float:
    cleaned = clean_cell(raw)
    if not cleaned:
        return 0.0
    return float(cleaned)


def parse_component_header(header: str) -> dict[str, Any]:
    text = clean_cell(header)
    m = re.match(r"^(.*?)\s*\((\d+(?:\.\d+)?)\)$", text)
    if m:
        label = m.group(1).strip()
        max_marks = float(m.group(2))
    else:
        label = text
        max_marks = 0.0
    key = re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")
    return {"key": key, "label": label, "maxMarks": max_marks}


def extract_instructor(page_text: str) -> str:
    for line in page_text.splitlines():
        if "Coordinator/Instructor" in line:
            parts = line.split(":", 1)
            if len(parts) == 2:
                return parts[1].strip()
    return ""


def main() -> None:
    if not PDF_DIR.exists():
        raise FileNotFoundError(f"PDF directory not found: {PDF_DIR}")

    subjects: list[dict[str, Any]] = []
    students_by_reg: dict[str, dict[str, Any]] = {}

    for filename in sorted(SUBJECT_META.keys()):
        subj_id, subj_name = SUBJECT_META[filename]
        pdf_path = PDF_DIR / filename
        if not pdf_path.exists():
            raise FileNotFoundError(f"Missing PDF: {pdf_path}")

        with pdfplumber.open(pdf_path) as pdf:
            page0_text = pdf.pages[0].extract_text() or ""
            instructor = extract_instructor(page0_text)

            t0 = pdf.pages[0].extract_tables()
            t1 = pdf.pages[1].extract_tables() if len(pdf.pages) > 1 else []

            # 1. Grade distribution table
            dist_rows = t0[0][1:]
            distribution: list[dict[str, Any]] = []
            expected_total_students: int | None = None
            for row in dist_rows:
                grade_label = normalize_grade(row[0] or "")
                rng = clean_cell(row[1])
                cnt = int(clean_cell(row[2]) or "0")
                if grade_label == "TOTAL STUDENT":
                    expected_total_students = cnt
                    continue
                distribution.append({"grade": grade_label, "range": rng, "count": cnt})

            # 2. Student table header + rows
            hdr_row = [clean_cell(c) for c in t0[1][1]]
            total_idx = next(
                (i for i, h in enumerate(hdr_row) if h.lower().startswith("total")),
                None,
            )
            if total_idx is None:
                raise ValueError(f"{filename}: could not find Total column in {hdr_row}")

            comp_defs = [parse_component_header(h) for h in hdr_row[3:total_idx]]

            grade_idx = total_idx + 1
            att_idx = total_idx + 2
            reval_idx = total_idx + 3
            makeup_idx = total_idx + 4
            final_grade_idx = total_idx + 5
            remarks_idx = total_idx + 6

            raw_rows = list(t0[1][2:])
            if t1 and t1[0]:
                for r in t1[0]:
                    first_cell = clean_cell(r[0])
                    if first_cell.isdigit():
                        raw_rows.append(r)

            if expected_total_students is not None and len(raw_rows) != expected_total_students:
                raise AssertionError(
                    f"{filename}: extracted {len(raw_rows)} students, expected {expected_total_students}"
                )

            totals: list[float] = []
            grade_counts: dict[str, int] = {}

            for r in raw_rows:
                reg_no = clean_cell(r[1]).upper()
                name = clean_cell(r[2])
                if not reg_no:
                    raise AssertionError(f"{filename}: empty Reg No in row {r}")

                scores: dict[str, float] = {}
                comp_sum = 0.0
                for idx, comp in enumerate(comp_defs):
                    val = parse_float(r[3 + idx])
                    scores[comp["key"]] = val
                    comp_sum += val

                total = parse_float(r[total_idx])
                if abs(comp_sum - total) > 0.05:
                    raise AssertionError(
                        f"{filename} ({reg_no}): component sum {comp_sum} != total {total}"
                    )

                grade = normalize_grade(r[grade_idx])
                final_grade_raw = clean_cell(r[final_grade_idx]) if final_grade_idx < len(r) else ""
                final_grade = normalize_grade(final_grade_raw) if final_grade_raw else grade

                grade_counts[final_grade] = grade_counts.get(final_grade, 0) + 1
                totals.append(total)

                if reg_no not in students_by_reg:
                    students_by_reg[reg_no] = {
                        "regNo": reg_no,
                        "name": name,
                        "results": {},
                    }

                students_by_reg[reg_no]["results"][subj_id] = {
                    "scores": scores,
                    "total": total,
                    "grade": grade,
                    "finalGrade": final_grade,
                    "attendance": clean_cell(r[att_idx]) if att_idx < len(r) else "",
                    "reEvaluation": clean_cell(r[reval_idx]) if reval_idx < len(r) else "",
                    "makeUp": clean_cell(r[makeup_idx]) if makeup_idx < len(r) else "",
                    "remarks": clean_cell(r[remarks_idx]) if remarks_idx < len(r) else "",
                }

            # 3. Reconcile grade counts against Page-1 Grade Distribution table
            for band in distribution:
                actual_cnt = grade_counts.get(band["grade"], 0)
                if actual_cnt != band["count"]:
                    raise AssertionError(
                        f"{filename}: grade '{band['grade']}' count {actual_cnt} != PDF distribution {band['count']}"
                    )

            subjects.append(
                {
                    "id": subj_id,
                    "name": subj_name,
                    "instructor": instructor,
                    "components": comp_defs,
                    "distribution": distribution,
                    "stats": {
                        "count": len(totals),
                        "mean": round(statistics.mean(totals), 2),
                        "median": round(statistics.median(totals), 2),
                        "max": round(max(totals), 2),
                        "min": round(min(totals), 2),
                    },
                }
            )

    students = sorted(students_by_reg.values(), key=lambda s: s["regNo"])
    payload = {
        "metadata": {
            "institution": "IIM Bodh Gaya",
            "program": "E-MBA Batch II (2026-28)",
            "term": "Term I",
            "generatedAt": datetime.now(timezone.utc).isoformat(),
        },
        "subjects": subjects,
        "students": students,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"OK: extracted {len(subjects)} subjects and {len(students)} students -> {OUT_PATH}")


if __name__ == "__main__":
    main()
