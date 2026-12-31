import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

faqs = json.loads(
    (BASE.parent / "day-08-pdf-ingestion" / "faqs.json")
    .read_text(encoding="utf-8")
)

# 30 questions across all three manuals
selected_ids = [
    1, 2, 3, 5, 6, 8, 9, 10, 11, 13,
    16, 18, 19, 21, 23, 24, 25, 26, 27, 29,
    31, 33, 35, 36, 37, 39, 40, 41, 49, 50
]

rows = []

for faq in faqs:

    faq_id = faq["id"]

    if faq_id not in selected_ids:
        continue

    if faq_id <= 17:
        manual = 1
        local_index = faq_id - 1

    elif faq_id <= 34:
        manual = 2
        local_index = faq_id - 18

    else:
        manual = 3
        local_index = faq_id - 35

    page = local_index // 5 + 2

    rows.append({
        "id": faq_id,
        "question": faq["question"],
        "expected_answer": faq["answer"],
        "source": f"maintenance_manual_{manual}.pdf",
        "page": page
    })

with open(
    BASE / "golden_set.csv",
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=[
            "id",
            "question",
            "expected_answer",
            "source",
            "page"
        ]
    )

    writer.writeheader()
    writer.writerows(rows)

print(f"Golden dataset created: {len(rows)} questions")