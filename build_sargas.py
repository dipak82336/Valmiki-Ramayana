import os
import json

def build():
    # Load meanings database
    if not os.path.exists("meanings_db.json"):
        print("meanings_db.json not found")
        return

    with open("meanings_db.json", "r") as f:
        meanings_db = json.load(f)

    # Load raw shlokas
    if not os.path.exists("raw_shlokas.json"):
        print("raw_shlokas.json not found")
        return

    with open("raw_shlokas.json", "r") as f:
        raw_shlokas = json.load(f)

    # Group completed meanings by kanda and sarga
    sargas = {}

    for shloka_id, meaning in meanings_db.items():
        if shloka_id not in raw_shlokas:
            continue

        shloka_data = raw_shlokas[shloka_id]
        kanda = shloka_data["kanda"]
        sarga = shloka_data["sarga"]
        text = shloka_data["text"]

        if kanda not in sargas:
            sargas[kanda] = {}
        if sarga not in sargas[kanda]:
            sargas[kanda][sarga] = []

        sargas[kanda][sarga].append({
            "id": shloka_id,
            "text": text,
            "meaning": meaning
        })

    # Sort and output files
    for kanda, sarga_dict in sargas.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, shloka_list in sarga_dict.items():
            # Sort shlokas by their IDs
            shloka_list.sort(key=lambda x: x["id"])

            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")
            with open(sarga_file, "w", encoding="utf-8") as f:
                for idx, shloka in enumerate(shloka_list):
                    if idx > 0:
                        f.write("\n\n")
                    f.write("**श्लोकः**\n")
                    f.write(f"{shloka['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{shloka['meaning']}")

if __name__ == "__main__":
    build()
