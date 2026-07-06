import os
import json

def build():
    with open("extracted_shlokas.json", "r", encoding="utf-8") as f:
        shlokas = json.load(f)

    with open("meanings_db.json", "r", encoding="utf-8") as f:
        meanings_db = json.load(f)

    sarga_data = {}

    for shloka in shlokas:
        shloka_id = shloka["id"]
        if shloka_id in meanings_db:
            kanda = shloka["kanda"]
            sarga = shloka["sarga"]
            text = shloka["text"]
            meaning = meanings_db[shloka_id]["meaning"]

            key = (kanda, sarga)
            if key not in sarga_data:
                sarga_data[key] = []

            sarga_data[key].append({
                "text": text,
                "meaning": meaning
            })

    for (kanda, sarga), items in sarga_data.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

        with open(sarga_file, "w", encoding="utf-8") as f:
            for i, item in enumerate(items):
                f.write("**श्लोकः**\n")
                f.write(f"{item['text']}\n\n")
                f.write("**संस्कृतार्थः**\n")
                f.write(f"{item['meaning']}\n")
                if i < len(items) - 1:
                    f.write("\n")

if __name__ == "__main__":
    build()
