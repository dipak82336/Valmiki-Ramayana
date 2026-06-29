import json
import os
from collections import defaultdict

def build_sargas():
    # Read the parsed original shlokas
    with open('parsed_shlokas.json', 'r', encoding='utf-8') as f:
        all_shlokas = json.load(f)

    # Read our generated meanings database
    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings = json.load(f)

    # Group by Kanda and Sarga based on what we have meanings for
    sargas_data = defaultdict(lambda: defaultdict(list))

    for shloka_id, meaning in meanings.items():
        if shloka_id in all_shlokas:
            shloka_info = all_shlokas[shloka_id]
            kanda = shloka_info['kanda']
            sarga = shloka_info['sarga']
            text = shloka_info['text']
            sargas_data[kanda][sarga].append({
                'id': shloka_id,
                'text': text,
                'meaning': meaning
            })

    # Write to files
    for kanda, sargas in sargas_data.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, shlokas in sargas.items():
            # Sort by ID to keep them in order
            shlokas.sort(key=lambda x: x['id'])

            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")
            with open(sarga_file, 'w', encoding='utf-8') as f:
                for shloka in shlokas:
                    f.write("**श्लोकः**\n")
                    f.write(f"{shloka['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{shloka['meaning']}\n\n")

if __name__ == '__main__':
    build_sargas()
