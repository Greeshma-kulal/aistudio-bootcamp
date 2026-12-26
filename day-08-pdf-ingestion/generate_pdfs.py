import json
import shutil
from pathlib import Path
import pymupdf

previous = Path("../day-07-vector-search")

shutil.copy(previous / "faqs.json", "faqs.json")
shutil.copy(previous / "test_queries.json", "test_queries.json")

faqs = json.loads(Path("faqs.json").read_text(encoding="utf-8"))

folder = Path("manuals")
folder.mkdir(exist_ok=True)

groups = [faqs[:17], faqs[17:34], faqs[34:]]

for number, entries in enumerate(groups, start=1):

    doc = pymupdf.open()

    # Create a reference table
    page = doc.new_page()

    page.insert_text(
        (50, 50),
        f"Equipment Maintenance Manual - Part {number}",
        fontsize=16
    )

    rows = [
        ["Field", "Value"],
        ["Document", f"Manual {number}"],
        ["FAQ count", str(len(entries))],
        ["Category", "Equipment maintenance"],
        ["Type", "Demonstration manual"]
    ]

    for i, row in enumerate(rows):
        for j, value in enumerate(row):

            x = 50 + j * 220
            y = 80 + i * 30

            page.draw_rect(
                pymupdf.Rect(x, y, x + 220, y + 30)
            )

            page.insert_text(
                (x + 8, y + 19),
                value,
                fontsize=11
            )

    # Add FAQ sections
    for start in range(0, len(entries), 5):

        page = doc.new_page()
        y = 50

        for faq in entries[start:start + 5]:

            heading = f"FAQ {faq['id']}: {faq['question']}"

            page.insert_text(
                (45, y),
                heading,
                fontsize=12,
                fontname="hebo"
            )

            page.insert_textbox(
                pymupdf.Rect(45, y + 15, 550, y + 70),
                faq["answer"],
                fontsize=11
            )

            y += 115

    path = folder / f"maintenance_manual_{number}.pdf"

    doc.save(str(path))
    doc.close()

    print(f"Created: {path}")

print("All 3 manuals generated successfully!")