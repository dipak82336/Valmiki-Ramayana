import json
import os

def build_sargas():
    # Load meanings database
    meanings_db = {}
    if os.path.exists("meanings_db.json"):
        with open("meanings_db.json", "r") as f:
            meanings_db = json.load(f)

    # Load extracted shlokas
    with open("extracted_shlokas.json", "r") as f:
        shlokas = json.load(f)

    sarga_data = {}

    # We only process shlokas that have meanings in meanings_db.json
    for shloka_id, meaning in meanings_db.items():
        if shloka_id in shlokas:
            kanda = shlokas[shloka_id]["kanda"]
            sarga = shlokas[shloka_id]["sarga"]
            text = shlokas[shloka_id]["text"]

            if kanda not in sarga_data:
                sarga_data[kanda] = {}
            if sarga not in sarga_data[kanda]:
                sarga_data[kanda][sarga] = []

            sarga_data[kanda][sarga].append({
                "id": shloka_id,
                "text": text,
                "meaning": meaning
            })

    # Write files
    for kanda, sargas in sarga_data.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, sarga_shlokas in sargas.items():
            # Sort by shloka ID to maintain order
            sarga_shlokas.sort(key=lambda x: x["id"])

            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")
            with open(sarga_file, "w") as f:
                for item in sarga_shlokas:
                    f.write("**श्लोकः**\n")
                    f.write(f"{item['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{item['meaning']}\n\n")

if __name__ == "__main__":
    build_sargas()
