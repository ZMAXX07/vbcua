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
            print(f"FILE HEADER/FOOTER: {phase}/{f}")
            print(f"=========================================")
            doc = docx.Document(filepath)
            
            for sec_idx, section in enumerate(doc.sections):
                print(f"Section {sec_idx}:")
                header = section.header
                footer = section.footer
                
                print("  Header Paragraphs:")
                for p_idx, p in enumerate(header.paragraphs):
                    print(f"    P{p_idx}: {repr(p.text)}")
                    inline_shapes = p._element.xpath('.//w:drawing')
                    if inline_shapes:
                        print(f"      P{p_idx} has drawing element: count = {len(inline_shapes)}")
                
                print("  Footer Paragraphs:")
                for p_idx, p in enumerate(footer.paragraphs):
                    print(f"    P{p_idx}: {repr(p.text)}")
                    inline_shapes = p._element.xpath('.//w:drawing')
                    if inline_shapes:
                        print(f"      P{p_idx} has drawing element: count = {len(inline_shapes)}")
            break # just first one
