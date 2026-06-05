import os
import re
from collections import defaultdict
from meanings_db import MEANINGS

def parse_markdowns(folder):
    """Parses original markdown files into a dictionary of shlokas with their Kanda and Sarga."""
    shlokas = {}
    kanda = None
    sarga = None

    for filename in sorted(os.listdir(folder)):
        if not filename.endswith('.md'):
            continue
        path = os.path.join(folder, filename)
        with open(path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        current_id = None
        current_text = []
        for line in lines:
            line = line.strip()
            if line.startswith('# काण्डम्'):
                match = re.search(r'\d+', line)
                if match:
                    kanda = match.group()
            elif line.startswith('## सर्गः'):
                match = re.search(r'\d+', line)
                if match:
                    sarga = match.group()
            elif line.startswith('### R_'):
                if current_id:
                    shlokas[current_id] = {'kanda': kanda, 'sarga': sarga, 'text': '\n'.join(current_text).strip()}
                current_id = line.replace('### ', '').strip()
                current_text = []
            elif line == '---' or line == '':
                continue
            else:
                if current_id:
                    current_text.append(line)
        if current_id:
            shlokas[current_id] = {'kanda': kanda, 'sarga': sarga, 'text': '\n'.join(current_text).strip()}

    return shlokas

def main():
    # Parse all original shlokas
    shlokas_db = parse_markdowns('shlokas')

    # Organize translated shlokas by Kanda and Sarga
    structured_data = defaultdict(lambda: defaultdict(list))

    for sid, meaning in MEANINGS.items():
        if sid in shlokas_db:
            kanda = shlokas_db[sid]['kanda']
            sarga = shlokas_db[sid]['sarga']
            original_text = shlokas_db[sid]['text']

            structured_data[kanda][sarga].append({
                'id': sid,
                'original': original_text,
                'meaning': meaning
            })
        else:
            print(f"Warning: Shloka {sid} not found in the original texts.")

    # Create directories and write markdown files
    for kanda, sargas in structured_data.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, sarga_shlokas in sargas.items():
            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

            with open(sarga_file, 'w', encoding='utf-8') as f:
                for idx, entry in enumerate(sarga_shlokas):
                    f.write("**श्लोकः**\n")
                    f.write(f"{entry['original']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{entry['meaning']}\n")

                    if idx < len(sarga_shlokas) - 1:
                        f.write("\n---\n\n")

if __name__ == "__main__":
    main()
