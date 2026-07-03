import json
import os

def build_sargas():
    with open("extracted_shlokas.json", "r", encoding="utf-8") as f:
        extracted = json.load(f)

    with open("meanings_db.json", "r", encoding="utf-8") as f:
        meanings = json.load(f)

    # Group meanings by kanda and sarga
    sarga_contents = {}

    for shloka_id, meaning in meanings.items():
        if shloka_id in extracted:
            shloka_data = extracted[shloka_id]
            kanda = shloka_data["kanda"]
            sarga = shloka_data["sarga"]
            text = shloka_data["text"]

            if kanda not in sarga_contents:
                sarga_contents[kanda] = {}
            if sarga not in sarga_contents[kanda]:
                sarga_contents[kanda][sarga] = []

            sarga_contents[kanda][sarga].append({
                "id": shloka_id,
                "text": text,
                "meaning": meaning
            })

    # Sort and write files
    for kanda, sargas in sarga_contents.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, items in sargas.items():
            # Sort by ID (assumes R_x,xxx.xxx sorts correctly as string)
            items.sort(key=lambda x: x["id"])

            filepath = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

            with open(filepath, "w", encoding="utf-8") as f:
                for item in items:
                    f.write("**श्लोकः**\n")
                    f.write(f"{item['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{item['meaning']}\n\n")

if __name__ == "__main__":
    build_sargas()
