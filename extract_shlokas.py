import os
import re
import json

def parse_files(directory):
    shlokas = []

    # Sort files to ensure order if necessary, though each file is independent
    files = sorted([f for f in os.listdir(directory) if f.endswith('.md')])

    for filename in files:
        filepath = os.path.join(directory, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        current_kanda = None
        current_sarga = None
        current_id = None
        current_text = []

        i = 0
        while i < len(lines):
            line = lines[i].strip()

            kanda_match = re.match(r'^# काण्डम्\s+(\d+)', line)
            sarga_match = re.match(r'^## सर्गः\s+(\d+)', line)
            id_match = re.match(r'^###\s+(R_\d+,\d+\.\d+)', line)

            if kanda_match:
                current_kanda = int(kanda_match.group(1))
            elif sarga_match:
                current_sarga = int(sarga_match.group(1))
            elif id_match:
                # We hit a new ID, if we had one previously, save it
                if current_id and current_text:
                    shlokas.append({
                        "id": current_id,
                        "kanda": current_kanda,
                        "sarga": current_sarga,
                        "text": "\n".join(current_text).strip()
                    })
                current_id = id_match.group(1)
                current_text = []
            elif current_id and line and line != '---':
                # Skip '---' and empty lines
                current_text.append(line)

            i += 1

        # Save the last one
        if current_id and current_text:
            shlokas.append({
                "id": current_id,
                "kanda": current_kanda,
                "sarga": current_sarga,
                "text": "\n".join(current_text).strip()
            })

    with open('extracted_shlokas.json', 'w', encoding='utf-8') as f:
        json.dump(shlokas, f, ensure_ascii=False, indent=2)

if __name__ == '__main__':
    parse_files('shlokas')
