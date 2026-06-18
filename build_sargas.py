import os
import json
import re

def build_sargas():
    # Load the databases
    with open('shlokas_db.json', 'r', encoding='utf-8') as f:
        shlokas_db = json.load(f)

    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings_db = json.load(f)

    # Structure to hold the data:
    # { kanda_num: { sarga_num: [ {shloka_id, text, meaning} ] } }
    kanda_sarga_data = {}

    # regex to extract Kanda and Sarga from shloka ID
    # Format: R_K,SSS.NNN
    # K = Kanda (1-7), SSS = Sarga, NNN = Shloka number
    id_regex = re.compile(r'^R_(\d+),(\d+)\.\d+$')

    for shloka_id, meaning in meanings_db.items():
        if shloka_id not in shlokas_db:
            print(f"Warning: Shloka {shloka_id} not found in shlokas_db.json")
            continue

        match = id_regex.match(shloka_id)
        if not match:
            print(f"Warning: Shloka ID {shloka_id} format invalid")
            continue

        kanda_num = int(match.group(1))
        sarga_num = int(match.group(2))

        if kanda_num not in kanda_sarga_data:
            kanda_sarga_data[kanda_num] = {}
        if sarga_num not in kanda_sarga_data[kanda_num]:
            kanda_sarga_data[kanda_num][sarga_num] = []

        kanda_sarga_data[kanda_num][sarga_num].append({
            "id": shloka_id,
            "text": shlokas_db[shloka_id]["text"],
            "meaning": meaning
        })

    # Now create the directories and files
    for kanda_num, sargas in kanda_sarga_data.items():
        kanda_dir = f"Kanda_{kanda_num}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga_num, shlokas in sargas.items():
            sarga_filepath = os.path.join(kanda_dir, f"Sarga_{sarga_num}.md")

            # Sort shlokas by ID to ensure correct order
            shlokas.sort(key=lambda x: x["id"])

            with open(sarga_filepath, 'w', encoding='utf-8') as f:
                for shloka in shlokas:
                    f.write("**श्लोकः**\n")
                    f.write(f"{shloka['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{shloka['meaning']}\n\n")

if __name__ == "__main__":
    build_sargas()
