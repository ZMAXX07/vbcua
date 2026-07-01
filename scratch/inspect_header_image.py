import docx
import os

filepath = r"c:\Users\aslam\OneDrive\Desktop\vbcua\docs\1. Brainstorming & Ideation\brainstorming_and_ideation.docx"
doc = docx.Document(filepath)
section = doc.sections[0]
header = section.header
p = header.paragraphs[0]

print("Paragraph alignment:", p.alignment)
print("Runs in header paragraph:", len(p.runs))
for r_idx, run in enumerate(p.runs):
    print(f"Run {r_idx} text: {repr(run.text)}")
    # check inline shapes
    inline_shapes = p._element.xpath('.//w:drawing')
    print(f"Drawing count: {len(inline_shapes)}")
    # We can check the dimensions from the inline shapes of the document
    for shape in doc.inline_shapes:
        print(f"Global Inline Shape: width={shape.width}, height={shape.height}, type={shape.type}")
