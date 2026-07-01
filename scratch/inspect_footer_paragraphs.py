import docx
import os

filepath = r"c:\Users\aslam\OneDrive\Desktop\vbcua\docs\1. Brainstorming & Ideation\brainstorming_and_ideation.docx"
doc = docx.Document(filepath)
footer = doc.sections[0].footer

print("Number of paragraphs in footer:", len(footer.paragraphs))
for p_idx, p in enumerate(footer.paragraphs):
    print(f"P{p_idx} xml: {p._element.xml}")
