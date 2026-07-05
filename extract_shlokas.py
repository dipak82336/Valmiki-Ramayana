import os
import re
import json

shlokas_dir = 'shlokas'
files = sorted(os.listdir(shlokas_dir))

all_shlokas = []

for filename in files:
    if not filename.endswith('.md'):
        continue
    filepath = os.path.join(shlokas_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    lines = content.split('\n')
    current_kanda = None
    current_sarga = None
    current_id = None
    current_text = []

    for line in lines:
        if line.startswith('# काण्डम् '):
            current_kanda = int(re.search(r'\d+', line).group())
        elif line.startswith('## सर्गः '):
            current_sarga = int(re.search(r'\d+', line).group())
        elif line.startswith('### R_'):
            current_id = line.replace('### ', '').strip()
            current_text = []
        elif line.startswith('---'):
            if current_id and current_text:
                all_shlokas.append({
                    'kanda': current_kanda,
                    'sarga': current_sarga,
                    'id': current_id,
                    'text': '\n'.join(current_text).strip()
                })
                current_id = None
                current_text = []
        else:
            if current_id:
                if line.strip() != '':
                    current_text.append(line.strip())

    if current_id and current_text:
        all_shlokas.append({
            'kanda': current_kanda,
            'sarga': current_sarga,
            'id': current_id,
            'text': '\n'.join(current_text).strip()
        })

with open('extracted_shlokas.json', 'w', encoding='utf-8') as f:
    json.dump(all_shlokas, f, ensure_ascii=False, indent=2)

print(f"Extracted {len(all_shlokas)} shlokas.")
