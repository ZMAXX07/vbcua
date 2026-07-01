import docx
import os

docs_dir = r"c:\Users\aslam\OneDrive\Desktop\vbcua\docs"
out_dir = r"c:\Users\aslam\OneDrive\Desktop\vbcua\scratch\extracted_text"
os.makedirs(out_dir, exist_ok=True)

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
            doc = docx.Document(filepath)
            
            out_file = os.path.join(out_dir, f.replace(".docx", ".txt"))
            with open(out_file, "w", encoding="utf-8") as out:
                out.write(f"=== FILE: {f} ===\n\n")
                
                # Write paragraphs
                out.write("--- PARAGRAPHS ---\n")
                for p in doc.paragraphs:
                    out.write(p.text + "\n")
                
                # Write tables
                out.write("\n--- TABLES ---\n")
                for t_idx, table in enumerate(doc.tables):
                    out.write(f"\nTable {t_idx}:\n")
                    for row in table.rows:
                        cells = [cell.text.strip().replace('\n', ' ') for cell in row.cells]
                        out.write(" | ".join(cells) + "\n")
            print(f"Extracted {f} to {out_file}")
