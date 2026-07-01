import docx
import os

docs_dir = r"c:\Users\aslam\OneDrive\Desktop\vbcua\docs"
phases = [
    "1. Brainstorming & Ideation",
    "2. Requirement Analysis",
    "3. Project Design Phase",
    "4. Project Planning Phase",
    "5. Project Development Phase",
    "6. Project Testing",
    "7. Project Documentation",
    "8. Project Demonstration"
]

for phase in phases:
    phase_dir = os.path.join(docs_dir, phase)
    if not os.path.exists(phase_dir):
        continue
    for f in os.listdir(phase_dir):
        if f.endswith(".docx"):
            filepath = os.path.join(phase_dir, f)
            print(f"\n=========================================")
            print(f"FILE: {phase}/{f}")
            print(f"=========================================")
            doc = docx.Document(filepath)
            
            print("--- PARAGRAPHS ---")
            for i, p in enumerate(doc.paragraphs):
                if p.text.strip():
                    print(f"[{i}]: {p.text[:200]}")
            
            print("--- TABLES ---")
            for t_idx, table in enumerate(doc.tables):
                print(f"Table {t_idx} (rows={len(table.rows)}, cols={len(table.columns)}):")
                for r_idx, row in enumerate(table.rows[:3]):  # show first 3 rows
                    cells = [cell.text.strip().replace('\n', ' ')[:50] for cell in row.cells]
                    print(f"  Row {r_idx}: {cells}")
