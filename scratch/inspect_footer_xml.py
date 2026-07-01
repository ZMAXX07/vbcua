import docx
import os

filepath = r"c:\Users\aslam\OneDrive\Desktop\vbcua\docs\1. Brainstorming & Ideation\brainstorming_and_ideation.docx"
doc = docx.Document(filepath)
footer = doc.sections[0].footer

print("Footer XML:\n", footer._element.xml[:1000])
