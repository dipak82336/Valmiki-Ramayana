import os
import json

DB_FILE = "meanings_db.json"

def main():
    if not os.path.exists(DB_FILE):
        print(f"Error: Database {DB_FILE} not found.")
        return

    with open(DB_FILE, "r", encoding="utf-8") as f:
        db = json.load(f)

    sargas_data = {}

    for shloka_id, data in db.items():
        kanda = data["kanda"]
        sarga = data["sarga"]

        if kanda not in sargas_data:
            sargas_data[kanda] = {}
        if sarga not in sargas_data[kanda]:
            sargas_data[kanda][sarga] = []

        sargas_data[kanda][sarga].append({
            "id": shloka_id,
            "text": data["text"],
            "meaning": data["meaning"]
        })

    for kanda, sargas in sargas_data.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, shlokas in sargas.items():
            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

            # Sort shlokas by ID to maintain order
            shlokas.sort(key=lambda x: x["id"])

            with open(sarga_file, "w", encoding="utf-8") as f:
                for shloka in shlokas:
                    f.write("**श्लोकः**\n")
                    f.write(f"{shloka['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{shloka['meaning']}\n\n")

    print("Build complete.")

if __name__ == "__main__":
    main()
