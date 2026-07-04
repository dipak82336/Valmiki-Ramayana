import json
import os

def build():
    # Load extracted source data
    with open('extracted_shlokas.json', 'r', encoding='utf-8') as f:
        shlokas = json.load(f)

    # Load meanings database
    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings = json.load(f)

    # Group translated shlokas by Kanda and Sarga
    # Iterate through extracted shlokas, but only process those present in the meanings DB
    # Do not explicitly skip, just build based on available meanings
    sarga_data = {}

    for shloka in shlokas:
        r_id = shloka['r_id']
        if r_id in meanings:
            kanda = shloka['kanda']
            sarga = shloka['sarga']
            key = (kanda, sarga)
            if key not in sarga_data:
                sarga_data[key] = []

            sarga_data[key].append({
                'r_id': r_id,
                'text': shloka['text'],
                'meaning': meanings[r_id]
            })

    # Build the directory structure and files
    for (kanda, sarga), items in sarga_data.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        file_path = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

        with open(file_path, 'w', encoding='utf-8') as f:
            for i, item in enumerate(items):
                f.write("**श्लोकः**\n")
                f.write(f"{item['text']}\n\n")
                f.write("**संस्कृतार्थः**\n")
                f.write(f"{item['meaning']}\n")
                if i < len(items) - 1:
                    f.write("\n")

if __name__ == "__main__":
    build()
