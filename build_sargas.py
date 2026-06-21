import json
import os
from collections import defaultdict

def main():
    with open('parsed_shlokas.json', 'r', encoding='utf-8') as f:
        shlokas_db = json.load(f)

    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings_db = json.load(f)

    # Group completed shlokas by kanda and sarga
    # Structure: kanda -> sarga -> list of (r_id, original_text, meaning)
    sargas = defaultdict(lambda: defaultdict(list))

    for r_id, meaning in meanings_db.items():
        if r_id in shlokas_db:
            kanda = shlokas_db[r_id]['kanda']
            sarga = shlokas_db[r_id]['sarga']
            text = shlokas_db[r_id]['text']
            sargas[kanda][sarga].append((r_id, text, meaning))

    # Build files
    for kanda, sarga_dict in sargas.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, items in sarga_dict.items():
            # Sort items by r_id
            items.sort(key=lambda x: x[0])

            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

            with open(sarga_file, 'w', encoding='utf-8') as f:
                for r_id, text, meaning in items:
                    f.write("**श्लोकः**\n")
                    f.write(f"{text}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{meaning}\n\n")

    print(f"Built files for {len(meanings_db)} processed shlokas.")

if __name__ == '__main__':
    main()
