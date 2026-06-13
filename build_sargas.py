import json
import os

def build_sargas():
    # Load the parsed original shlokas and the generated meanings
    try:
        with open('parsed_shlokas.json', 'r', encoding='utf-8') as f:
            parsed = json.load(f)
    except FileNotFoundError:
        print("parsed_shlokas.json not found.")
        return

    try:
        with open('meanings_db.json', 'r', encoding='utf-8') as f:
            meanings = json.load(f)
    except FileNotFoundError:
        print("meanings_db.json not found.")
        return

    # Structure to hold our dynamically built sargas
    sargas_data = {}

    # Iterate through ONLY the keys present in meanings_db.json
    for shloka_id in sorted(meanings.keys()):
        # Get the original parsed data
        shloka_data = parsed.get(shloka_id)
        if not shloka_data:
            print(f"Warning: {shloka_id} not found in parsed shlokas.")
            continue

        meaning_text = meanings[shloka_id]['meaning']
        original_text = shloka_data['text']
        kanda = shloka_data['kanda']
        sarga = shloka_data['sarga']

        if kanda not in sargas_data:
            sargas_data[kanda] = {}
        if sarga not in sargas_data[kanda]:
            sargas_data[kanda][sarga] = []

        sargas_data[kanda][sarga].append({
            'id': shloka_id,
            'original': original_text,
            'meaning': meaning_text
        })

    # Create directories and write the markdown files
    for kanda, sargas in sargas_data.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, shlokas in sargas.items():
            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

            with open(sarga_file, 'w', encoding='utf-8') as f:
                for i, s in enumerate(shlokas):
                    f.write("**श्लोकः**\n")
                    f.write(f"{s['original']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{s['meaning']}\n")

                    if i < len(shlokas) - 1:
                        f.write("\n")

if __name__ == "__main__":
    build_sargas()
