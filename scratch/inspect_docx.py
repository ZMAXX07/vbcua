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

print("Scanning existing docx files:")
for phase in phases:
    phase_dir = os.path.join(docs_dir, phase)
    if not os.path.exists(phase_dir):
        print(f"Directory not found: {phase_dir}")
        continue
    files = os.listdir(phase_dir)
    print(f"\n--- {phase} ---")
    for f in files:
        if f.endswith(".docx"):
            filepath = os.path.join(phase_dir, f)
            try:
                doc = docx.Document(filepath)
                paragraphs = doc.paragraphs
                headings = [p.text for p in paragraphs if p.style.name.startswith("Heading")]
                num_tables = len(doc.tables)
                print(f"File: {f}")
                print(f"  Paragraphs: {len(paragraphs)}")
                print(f"  Tables: {num_tables}")
                print(f"  Headings (first 5): {headings[:5]}")
            except Exception as e:
                print(f"  Error reading {f}: {e}")
