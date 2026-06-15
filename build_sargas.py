import json
import os
import re
import glob

def build_sargas():
    # Load meanings database
    db_file = "meanings_db.json"
    if not os.path.exists(db_file):
        print(f"Error: {db_file} not found.")
        return

    with open(db_file, "r", encoding="utf-8") as f:
        meanings = json.load(f)

    print(f"Loaded {len(meanings)} meanings.")

    # Find all source files
    source_files = sorted(glob.glob("shlokas/sa_rAmAyaNa_artha_*.md"))

    # We will build output dynamically based on what's in meanings
    # To do this efficiently, we'll scan the source files to map R_id -> Shloka Text, Kanda, Sarga
    shloka_data = {} # R_id -> {text, kanda, sarga}

    for filename in source_files:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()

        kanda = None
        sarga = None

        lines = content.split('\n')
        current_shloka_id = None
        current_shloka_lines = []

        for line in lines:
            kanda_match = re.match(r'^# काण्डम् (\d+)', line)
            if kanda_match:
                kanda = int(kanda_match.group(1))
                continue

            sarga_match = re.match(r'^## सर्गः (\d+)', line)
            if sarga_match:
                sarga = int(sarga_match.group(1))
                continue

            r_id_match = re.match(r'^### (R_\d+,\d+\.\d+)', line)
            if r_id_match:
                # Save previous shloka if exists
                if current_shloka_id and kanda is not None and sarga is not None:
                    text = '\n'.join(current_shloka_lines).strip()
                    # Clean up
                    text = text.replace(f" {current_shloka_id}", "").replace(current_shloka_id, "").strip()
                    shloka_data[current_shloka_id] = {
                        'text': text,
                        'kanda': kanda,
                        'sarga': sarga
                    }

                current_shloka_id = r_id_match.group(1)
                current_shloka_lines = []
                continue

            if current_shloka_id and not line.startswith('---') and not line.startswith('## '):
                if line.strip():
                    current_shloka_lines.append(line.strip())

        # Save the last shloka in the file
        if current_shloka_id and kanda is not None and sarga is not None:
            text = '\n'.join(current_shloka_lines).strip()
            text = text.replace(f" {current_shloka_id}", "").replace(current_shloka_id, "").strip()
            shloka_data[current_shloka_id] = {
                'text': text,
                'kanda': kanda,
                'sarga': sarga
            }

    print(f"Parsed {len(shloka_data)} shlokas from source files.")

    # Organize meanings by Kanda and Sarga
    output_structure = {} # Kanda -> Sarga -> list of (R_id, text, meaning)

    for r_id, meaning in meanings.items():
        if r_id in shloka_data:
            kanda = shloka_data[r_id]['kanda']
            sarga = shloka_data[r_id]['sarga']
            text = shloka_data[r_id]['text']

            if kanda not in output_structure:
                output_structure[kanda] = {}
            if sarga not in output_structure[kanda]:
                output_structure[kanda][sarga] = []

            output_structure[kanda][sarga].append({
                'r_id': r_id,
                'text': text,
                'meaning': meaning
            })
        else:
            print(f"Warning: R_id {r_id} from meanings database not found in source files.")

    # Sort the shlokas by R_id to maintain order
    for kanda in output_structure:
        for sarga in output_structure[kanda]:
            output_structure[kanda][sarga].sort(key=lambda x: x['r_id'])

    # Write files
    for kanda, sargas in output_structure.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, items in sargas.items():
            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

            with open(sarga_file, 'w', encoding='utf-8') as f:
                for idx, item in enumerate(items):
                    f.write("**श्लोकः**\n")
                    f.write(f"{item['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{item['meaning']}\n")
                    if idx < len(items) - 1:
                        f.write("\n")

            print(f"Created {sarga_file} with {len(items)} shlokas.")

if __name__ == "__main__":
    build_sargas()
