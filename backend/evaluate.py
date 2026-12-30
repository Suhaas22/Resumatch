"""Pairwise ranking check: does a resume score higher on its own category's JD?

Usage: python evaluate.py Resume.csv jds.json
  Resume.csv : Kaggle "resume-dataset" (columns Resume_str, Category)
  jds.json   : {"CATEGORY": "job description text", ...} for every category
Random guessing scores 50%.
"""
import csv
import io
import json
import random
import sys

import pymupdf

from matcher.services.match_service import process_match


def as_pdf(text):
    doc = pymupdf.open()
    lines = [text[i:i + 90] for i in range(0, len(text), 90)]
    for start in range(0, max(len(lines), 1), 60):
        doc.new_page().insert_text((40, 40), lines[start:start + 60], fontsize=9)
    return io.BytesIO(doc.tobytes())


def main(resume_csv, jd_file):
    with open(jd_file, encoding="utf-8") as f:
        jds = json.load(f)
    csv.field_size_limit(10**7)
    with open(resume_csv, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    rng = random.Random(42)
    results = []
    for row in rows:
        category = row["Category"]
        wrong = rng.choice([c for c in sorted(jds) if c != category])
        right_score = process_match(as_pdf(row["Resume_str"]), jds[category])["score"]
        wrong_score = process_match(as_pdf(row["Resume_str"]), jds[wrong])["score"]
        results.append((category, wrong, right_score, wrong_score, right_score > wrong_score))

    with open("evaluation_results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["category", "wrong_category", "right_score", "wrong_score", "correct"])
        writer.writerows(results)
    print(f"Accuracy: {sum(r[-1] for r in results) / len(results):.1%} on {len(results)} resumes")


if __name__ == "__main__":
    main(*sys.argv[1:3])
