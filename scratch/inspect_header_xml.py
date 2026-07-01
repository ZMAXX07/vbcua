import docx
import os

filepath = r"c:\Users\aslam\OneDrive\Desktop\vbcua\docs\1. Brainstorming & Ideation\brainstorming_and_ideation.docx"
doc = docx.Document(filepath)
header = doc.sections[0].header

# Let's find the w:extent element inside the header xml
xml_str = header._element.xml
import re
extents = re.findall(r'<wp:extent\s+cx="(\d+)"\s+cy="(\d+)"', xml_str)
print("Extents in header XML:", extents)

# Convert English Metric Units (EMUs) to Inches and cm
# 1 inch = 914400 EMUs
# 1 cm = 360000 EMUs
for cx, cy in extents:
    cx_emu = int(cx)
    cy_emu = int(cy)
    print(f"EMU: cx={cx_emu}, cy={cy_emu}")
    print(f"Inches: cx={cx_emu / 914400:.3f}, cy={cy_emu / 914400:.3f}")
    print(f"cm: cx={cx_emu / 360000:.3f}, cy={cy_emu / 360000:.3f}")
