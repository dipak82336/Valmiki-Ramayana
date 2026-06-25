import os
import json
import glob
import re

def parse_original_files(shlokas_dir):
    """Parses original markdown files and returns a dict mapping R_id to (kanda, sarga, shloka_text)."""
    r_id_map = {}

    files = glob.glob(os.path.join(shlokas_dir, "*.md"))

    current_kanda = None
    current_sarga = None

    for filepath in files:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()

            i = 0
            while i < len(lines):
                line = lines[i].strip()

                # Match Kanda
                kanda_match = re.match(r'^#\s*काण्डम्\s+(\d+)', line)
                if kanda_match:
                    current_kanda = int(kanda_match.group(1))

                # Match Sarga
                sarga_match = re.match(r'^##\s*सर्गः\s+(\d+)', line)
                if sarga_match:
                    current_sarga = int(sarga_match.group(1))

                # Match R_ID block
                r_id_match = re.match(r'^###\s+(R_\d+,\d+\.\d+)', line)
                if r_id_match:
                    r_id = r_id_match.group(1)

                    # Read the shloka text until the next separator '---' or another '###'
                    shloka_lines = []
                    i += 1
                    while i < len(lines):
                        inner_line = lines[i].strip()
                        if inner_line == '---' or inner_line.startswith('### '):
                            i -= 1 # step back so outer loop can handle it
                            break
                        if inner_line:
                            shloka_lines.append(inner_line)
                        i += 1

                    shloka_text = '\n'.join(shloka_lines).strip()

                    if current_kanda is not None and current_sarga is not None:
                        r_id_map[r_id] = {
                            'kanda': current_kanda,
                            'sarga': current_sarga,
                            'text': shloka_text
                        }
                i += 1
    return r_id_map

def main():
    shlokas_dir = "shlokas"
    db_path = "meanings_db.json"

    if not os.path.exists(db_path):
        print(f"Database {db_path} not found.")
        return

    with open(db_path, 'r', encoding='utf-8') as f:
        meanings_db = json.load(f)

    r_id_map = parse_original_files(shlokas_dir)

    # We will build a nested dict: out_data[kanda][sarga] = list of (r_id, shloka_text, meaning)
    # Then we will write each sarga file.

    out_data = {}

    for r_id, meaning in meanings_db.items():
        if r_id in r_id_map:
            info = r_id_map[r_id]
            kanda = info['kanda']
            sarga = info['sarga']
            text = info['text']

            if kanda not in out_data:
                out_data[kanda] = {}
            if sarga not in out_data[kanda]:
                out_data[kanda][sarga] = []

            out_data[kanda][sarga].append({
                'r_id': r_id,
                'text': text,
                'meaning': meaning
            })
        else:
            print(f"Warning: R_id {r_id} not found in original files.")

    # Sort and write files
    for kanda, sargas in out_data.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, items in sargas.items():
            # Sort items by r_id to maintain order
            items.sort(key=lambda x: x['r_id'])

            sarga_filepath = os.path.join(kanda_dir, f"Sarga_{sarga}.md")
            with open(sarga_filepath, 'w', encoding='utf-8') as f:
                for item in items:
                    f.write("**श्लोकः**\n")
                    f.write(f"{item['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{item['meaning']}\n\n")

if __name__ == "__main__":
    main()
