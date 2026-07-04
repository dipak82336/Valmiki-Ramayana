import os
import re
import json
import glob

def extract():
    all_files = glob.glob('shlokas/*.md')
    data = []

    # Regex to capture:
    # 1. R_id: R_K,SSS.VVV[a-z]? (Group 1)
    # 2. Kanda (Group 2)
    # 3. Sarga (Group 3)
    # 4. Verse (Group 4)
    # 5. Shloka text (Group 5)
    pattern = re.compile(r'### (R_(\d+),(\d+)\.(\d+[a-z]?))\s*\n(.*?)(?=\n### |\n---|\Z)', re.DOTALL)

    for file in sorted(all_files):
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()
            matches = pattern.findall(content)
            for m in matches:
                r_id = m[0]
                kanda = int(m[1])
                sarga = int(m[2])
                verse = m[3]
                text = m[4].strip()
                data.append({
                    "r_id": r_id,
                    "kanda": kanda,
                    "sarga": sarga,
                    "verse": verse,
                    "text": text
                })

    with open('extracted_shlokas.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    extract()
