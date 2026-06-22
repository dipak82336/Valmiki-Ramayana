import json
import os
import re

DB_FILE = 'meanings_db.json'

def main():
    if not os.path.exists(DB_FILE):
        print(f"{DB_FILE} not found. Nothing to build.")
        return

    with open(DB_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Group by kanda and sarga
    # Structure:
    # {
    #   kanda_num: {
    #     sarga_num: [
    #       { "r_id": "...", "original": "...", "meaning": "..." }, ...
    #     ]
    #   }
    # }

    sargas = {}

    for r_id, info in data.items():
        # r_id format: R_1,001.001 (Kanda 1, Sarga 1, Shloka 1)
        # However, to be safe, we can expect kanda and sarga in the info dict
        kanda = info['kanda']
        sarga = info['sarga']

        if kanda not in sargas:
            sargas[kanda] = {}
        if sarga not in sargas[kanda]:
            sargas[kanda][sarga] = []

        sargas[kanda][sarga].append(info)

    for kanda, sarga_dict in sargas.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, shlokas in sarga_dict.items():
            # sort shlokas by their shloka_num
            shlokas.sort(key=lambda x: x['shloka_num'])

            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

            with open(sarga_file, 'w', encoding='utf-8') as f:
                for i, shloka in enumerate(shlokas):
                    f.write("**श्लोकः**\n")
                    f.write(shloka['original'].strip() + "\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(shloka['meaning'].strip() + "\n")

                    if i < len(shlokas) - 1:
                        f.write("\n")

    print("Build complete.")

if __name__ == "__main__":
    main()
