import json
import glob
import re
import os

# 1. Parse all original files into a lookup
shlokas_lookup = {}
files = glob.glob('shlokas/*.md')
for f in files:
    with open(f, 'r') as file:
        content = file.read()

    matches = re.findall(r'### (R_(\d+),(\d+)\.(\d+))\n\n(.*?)\n\n', content, re.DOTALL)
    for m in matches:
        shloka_id = m[0]
        shloka_text = m[4].strip()
        shlokas_lookup[shloka_id] = shloka_text

# 2. Load meanings
with open('meanings_db.json', 'r') as f:
    meanings = json.load(f)

# 3. Group meanings by Sarga
sargas = {}
for shloka_id, meaning in meanings.items():
    match = re.match(r'R_(\d+),(\d+)\.(\d+)', shloka_id)
    if match:
        k = int(match.group(1))
        s = int(match.group(2))
        shloka_num = int(match.group(3))

        sarga_key = (k, s)
        if sarga_key not in sargas:
            sargas[sarga_key] = []
        sargas[sarga_key].append((shloka_id, shloka_num, meaning))

# 4. Generate files
for (k, s), items in sargas.items():
    items.sort(key=lambda x: x[1])

    kanda_dir = f"Kanda_{k}"
    os.makedirs(kanda_dir, exist_ok=True)

    file_path = f"{kanda_dir}/Sarga_{s}.md"

    with open(file_path, "w", encoding="utf-8") as f:
        for idx, (shloka_id, shloka_num, meaning) in enumerate(items):
            shloka_text = shlokas_lookup.get(shloka_id, f"[Missing original text for {shloka_id}]")

            f.write(f"**श्लोकः**\n{shloka_text}\n\n**संस्कृतार्थः**\n{meaning}\n")
            if idx < len(items) - 1:
                f.write("\n")

print(f"Built {len(sargas)} sargas.")
