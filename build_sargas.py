import re
import json
import glob
import os
from collections import defaultdict

# 1. Load the database of completed meanings
with open('meanings_db.json', 'r', encoding='utf-8') as f:
    meanings_db = json.load(f)

# 2. Parse the original files to get the original shlokas
all_files = glob.glob('shlokas/*.md')
all_files.sort()

shlokas = []
kanda = None
sarga = None

kanda_re = re.compile(r'# काण्डम् (\d+)')
sarga_re = re.compile(r'## सर्गः (\d+)')
id_re = re.compile(r'### (R_\d+,\d+\.\d+)')

for filepath in all_files:
    with open(filepath, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    current_id = None
    current_text = []

    for line in lines:
        k_match = kanda_re.match(line)
        if k_match:
            kanda = int(k_match.group(1))
            continue

        s_match = sarga_re.match(line)
        if s_match:
            sarga = int(s_match.group(1))
            continue

        i_match = id_re.match(line)
        if i_match:
            if current_id:
                text_str = "".join(current_text).strip()
                if text_str:
                    shlokas.append({
                        'id': current_id,
                        'kanda': kanda,
                        'sarga': sarga,
                        'text': text_str
                    })
            current_id = i_match.group(1)
            current_text = []
            continue

        if current_id:
            if not line.startswith('---') and line.strip() != '':
                current_text.append(line)

    if current_id:
        text_str = "".join(current_text).strip()
        if text_str:
            shlokas.append({
                'id': current_id,
                'kanda': kanda,
                'sarga': sarga,
                'text': text_str
            })

# 3. Group by Kanda and Sarga, but ONLY for shlokas that exist in meanings_db
grouped = defaultdict(lambda: defaultdict(list))

for s in shlokas:
    sid = s['id']
    if sid in meanings_db:
        grouped[s['kanda']][s['sarga']].append({
            'id': sid,
            'text': s['text'],
            'meaning': meanings_db[sid]
        })

# 4. Generate the output directory and file structure
for k, sargas in grouped.items():
    dir_name = f"Kanda_{k}"
    os.makedirs(dir_name, exist_ok=True)

    for s_num, s_shlokas in sargas.items():
        file_path = os.path.join(dir_name, f"Sarga_{s_num}.md")

        with open(file_path, 'w', encoding='utf-8') as f:
            for i, shloka in enumerate(s_shlokas):
                f.write("**श्लोकः**\n")
                f.write(shloka['text'] + "\n\n")
                f.write("**संस्कृतार्थः**\n")
                f.write(shloka['meaning'] + "\n")

                # Add a separator if it's not the last one (optional, but good for md)
                if i < len(s_shlokas) - 1:
                    f.write("\n---\n\n")

print("Build complete.")
