import os

ext_dir = r"c:\Users\aslam\OneDrive\Desktop\vbcua\scratch\extracted_text"
for f in os.listdir(ext_dir):
    if f.endswith(".txt"):
        filepath = os.path.join(ext_dir, f)
        with open(filepath, "r", encoding="utf-8") as file:
            content = file.read()
            words = content.split()
            lines = content.splitlines()
            print(f"{f}: {len(lines)} lines, {len(words)} words, {len(content)} chars")
