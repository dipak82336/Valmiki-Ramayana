import os
import glob
import json
import re

def main():
    # Load the meanings database
    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings_db = json.load(f)

    # Process original markdown files to extract shlokas
    shloka_dict = {} # Mapping of R_id -> original shloka text
    sarga_kanda_mapping = {} # Mapping of R_id -> (Kanda, Sarga)

    md_files = glob.glob('shlokas/*.md')

    for filepath in md_files:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        current_kanda = None
        current_sarga = None
        current_id = None
        current_text = []

        for line in lines:
            line = line.strip()

            # Match Kanda
            kanda_match = re.match(r'^#\s*काण्डम्\s*(\d+)$', line)
            if kanda_match:
                current_kanda = kanda_match.group(1)
                continue

            # Match Sarga
            sarga_match = re.match(r'^##\s*सर्गः\s*(\d+)$', line)
            if sarga_match:
                current_sarga = sarga_match.group(1)
                continue

            # Match R_ identifier (e.g. ### R_1,001.001)
            id_match = re.match(r'^###\s*(R_\d+,\d+\.\d+)$', line)
            if id_match:
                if current_id and current_text:
                    shloka_dict[current_id] = "\n".join(current_text).strip()
                    if current_kanda and current_sarga:
                        sarga_kanda_mapping[current_id] = (current_kanda, current_sarga)

                current_id = id_match.group(1)
                current_text = []
                continue

            if current_id and line and not line.startswith('---'):
                current_text.append(line)

        # Handle last shloka in file
        if current_id and current_text:
            shloka_dict[current_id] = "\n".join(current_text).strip()
            if current_kanda and current_sarga:
                sarga_kanda_mapping[current_id] = (current_kanda, current_sarga)

    # Group completed translations by (Kanda, Sarga)
    # This ensures we dynamically output only translated shlokas and build the Sarga files natively
    sarga_outputs = {}

    for r_id, meaning in meanings_db.items():
        if r_id in shloka_dict and r_id in sarga_kanda_mapping:
            kanda, sarga = sarga_kanda_mapping[r_id]
            shloka_text = shloka_dict[r_id]

            key = (kanda, sarga)
            if key not in sarga_outputs:
                sarga_outputs[key] = []

            # Formatting as required
            formatted_entry = f"**श्लोकः**\n{shloka_text}\n\n**संस्कृतार्थः**\n{meaning}\n"
            sarga_outputs[key].append((r_id, formatted_entry))

    # Write out the generated files
    for (kanda, sarga), entries in sarga_outputs.items():
        dir_name = f"Kanda_{kanda}"
        os.makedirs(dir_name, exist_ok=True)

        file_path = os.path.join(dir_name, f"Sarga_{sarga}.md")

        # Sort entries by R_id to maintain order
        entries.sort(key=lambda x: x[0])

        with open(file_path, 'w', encoding='utf-8') as f:
            for _, entry_text in entries:
                f.write(entry_text)
                f.write("\n")

if __name__ == '__main__':
    main()
