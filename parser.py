import os
import re
import json
import glob

def parse_markdown(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    shlokas = []

    # We are looking for `# काण्डम् X` and `## सर्गः Y` and then the shlokas.
    # We can keep track of current Kanda and Sarga.
    current_kanda = None
    current_sarga = None

    lines = content.split('\n')

    current_shloka_text = []
    shloka_id = None

    for line in lines:
        kanda_match = re.match(r'^#\s*काण्डम्\s*(\d+)', line)
        sarga_match = re.match(r'^##\s*सर्गः\s*(\d+)', line)
        id_match = re.match(r'^###\s*(R_\d+,\d+\.\d+)', line)

        if kanda_match:
            current_kanda = int(kanda_match.group(1))
        elif sarga_match:
            current_sarga = int(sarga_match.group(1))
        elif id_match:
            if current_shloka_text and shloka_id:
                # Save previous shloka
                shlokas.append({
                    'kanda': current_kanda,
                    'sarga': current_sarga,
                    'id': shloka_id,
                    'text': '\n'.join(current_shloka_text).strip()
                })
            shloka_id = id_match.group(1)
            current_shloka_text = []
        elif line.startswith('---'):
            pass
        elif shloka_id and not kanda_match and not sarga_match and line.strip():
            # If it's part of a shloka (and not empty)
            if not line.startswith('#'):
                 current_shloka_text.append(line.strip())

    # Save the last one
    if current_shloka_text and shloka_id:
        shlokas.append({
            'kanda': current_kanda,
            'sarga': current_sarga,
            'id': shloka_id,
            'text': '\n'.join(current_shloka_text).strip()
        })

    return shlokas

def main():
    all_shlokas = []
    # Using glob to match the files. The order does not strictly matter,
    # but we will sort it to be deterministic.
    files = sorted(glob.glob('shlokas/*.md'))
    for file in files:
        print(f"Parsing {file}...")
        parsed = parse_markdown(file)
        all_shlokas.extend(parsed)

    print(f"Total parsed shlokas: {len(all_shlokas)}")

    with open('parsed_shlokas.json', 'w', encoding='utf-8') as f:
        json.dump(all_shlokas, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    main()
