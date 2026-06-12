import json
import os
import re
from pathlib import Path

def clean_shloka_text(text):
    # Remove the trailing `---` or any trailing empty lines/whitespace.
    # The regex earlier extracts `.strip()`, so we just want to remove any dangling `---`.
    lines = text.split('\n')
    cleaned_lines = []
    for line in lines:
        if line.strip() == '---':
            continue
        cleaned_lines.append(line)
    return '\n'.join(cleaned_lines).strip()

def build_sargas():
    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings = json.load(f)

    # We need to find the original shloka text for these meanings.
    # We will search through the markdown files in the shlokas directory.
    shloka_dir = Path('shlokas')
    shloka_files = list(shloka_dir.glob('*.md'))

    # Store found shlokas: { id: text }
    found_shlokas = {}

    for file_path in shloka_files:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            # Find all shlokas in this file
            matches = re.finditer(r'###\s+(R_\d+,\d+\.\d+)\s*\n+(.+?)(?=\n###|\Z)', content, re.DOTALL)
            for match in matches:
                shloka_id = match.group(1)
                if shloka_id in meanings:
                    found_shlokas[shloka_id] = clean_shloka_text(match.group(2))

    # Organize by Kanda and Sarga
    # ID format: R_X,YYY.ZZZ -> X = Kanda, YYY = Sarga, ZZZ = Shloka
    sargas_data = {}

    for shloka_id, meaning in meanings.items():
        if shloka_id not in found_shlokas:
            continue

        m = re.match(r'R_(\d+),(\d+)\.(\d+)', shloka_id)
        if m:
            kanda_num = int(m.group(1))
            sarga_num = int(m.group(2))
            shloka_num = int(m.group(3))

            key = (kanda_num, sarga_num)
            if key not in sargas_data:
                sargas_data[key] = []

            sargas_data[key].append({
                'id': shloka_id,
                'num': shloka_num,
                'original': found_shlokas[shloka_id],
                'meaning': meaning
            })

    # Generate files
    for (kanda_num, sarga_num), shlokas in sargas_data.items():
        # Sort shlokas by number to ensure correct order
        shlokas.sort(key=lambda x: x['num'])

        dir_name = f"Kanda_{kanda_num}"
        os.makedirs(dir_name, exist_ok=True)

        file_name = f"Sarga_{sarga_num}.md"
        file_path = os.path.join(dir_name, file_name)

        with open(file_path, 'w', encoding='utf-8') as f:
            for s in shlokas:
                f.write("**श्लोकः**\n")
                f.write(f"{s['original']}\n\n")
                f.write("**संस्कृतार्थः**\n")
                f.write(f"{s['meaning']}\n\n")

if __name__ == "__main__":
    build_sargas()
