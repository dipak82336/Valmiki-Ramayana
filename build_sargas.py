import os
import json
import re

def parse_all_shlokas(shloka_dir='shlokas'):
    shloka_dict = {}
    files = sorted(os.listdir(shloka_dir))

    current_kanda = None
    current_sarga = None

    for filename in files:
        if not filename.endswith('.md'):
            continue

        filepath = os.path.join(shloka_dir, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        i = 0
        while i < len(lines):
            line = lines[i].strip()
            if line.startswith('# काण्डम् '):
                current_kanda = line.replace('# काण्डम् ', '').strip()
            elif line.startswith('## सर्गः '):
                current_sarga = line.replace('## सर्गः ', '').strip()
            elif line.startswith('### R_'):
                shloka_id = line.replace('### ', '').strip()

                shloka_text_lines = []
                i += 1
                while i < len(lines):
                    next_line = lines[i].strip()
                    if next_line == '' or next_line == '---':
                        i += 1
                        continue
                    if next_line.startswith('#') or next_line.startswith('R_'):
                        break

                    shloka_text_lines.append(next_line)
                    i += 1

                shloka_dict[shloka_id] = {
                    'kanda': current_kanda,
                    'sarga': current_sarga,
                    'text': '\n'.join(shloka_text_lines)
                }
                continue
            i += 1

    return shloka_dict

def build_files():
    # Read the database of completed meanings
    try:
        with open('meanings_db.json', 'r', encoding='utf-8') as f:
            meanings = json.load(f)
    except FileNotFoundError:
        print("meanings_db.json not found")
        return

    # Parse all original shlokas
    shloka_dict = parse_all_shlokas()

    # Organize outputs by Kanda and Sarga dynamically based on the meanings database
    output_structure = {}

    # Iterate through the database of completed meanings
    # "The primary I/O script must not contain conditional logic that explicitly skips or ignores incomplete original dataset Sargas."
    # "Instead, it should be driven entirely by the generated database of completed meanings"
    for shloka_id, meaning in meanings.items():
        if shloka_id in shloka_dict:
            kanda = shloka_dict[shloka_id]['kanda']
            sarga = shloka_dict[shloka_id]['sarga']
            text = shloka_dict[shloka_id]['text']

            if kanda not in output_structure:
                output_structure[kanda] = {}
            if sarga not in output_structure[kanda]:
                output_structure[kanda][sarga] = []

            output_structure[kanda][sarga].append({
                'id': shloka_id,
                'text': text,
                'meaning': meaning
            })

    # Write output files
    for kanda, sargas in output_structure.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, shloka_list in sargas.items():
            sarga_filepath = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

            # Sort shlokas by ID (just to be safe, though dict order in 3.7+ usually holds)
            # IDs look like R_1,001.001
            # We can just write them in the order they appear in the json/shloka_dict

            with open(sarga_filepath, 'w', encoding='utf-8') as f:
                for idx, item in enumerate(shloka_list):
                    # Write the specific format
                    f.write("**श्लोकः**\n")
                    f.write(f"{item['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{item['meaning']}\n")

                    if idx < len(shloka_list) - 1:
                        f.write("\n")

if __name__ == "__main__":
    build_files()
    print("Build complete.")
