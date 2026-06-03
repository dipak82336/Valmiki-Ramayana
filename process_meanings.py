import os
import glob
import re

# Load available meanings
try:
    from meanings_db import MEANINGS
except ImportError:
    MEANINGS = {}

def process_shlokas():
    # Parse original shlokas
    shlokas = {}
    for fpath in glob.glob("shlokas/*.md"):
        with open(fpath, "r", encoding="utf-8") as f:
            content = f.read()
        parts = content.split("### R_")
        for part in parts[1:]:
            lines = part.strip().split("\n")
            if not lines: continue
            shloka_id = "R_" + lines[0].strip()

            # Extract kanda and sarga from ID, e.g., R_1,001.001
            try:
                kanda = int(shloka_id.split("_")[1].split(",")[0])
                sarga = int(shloka_id.split(",")[1].split(".")[0])
            except:
                continue

            text_lines = []
            for line in lines[1:]:
                line = line.strip()
                if line and line != "---" and not line.startswith("#"):
                    text_lines.append(line)
            shloka_text = "\n".join(text_lines)

            shlokas[shloka_id] = {
                "kanda": kanda,
                "sarga": sarga,
                "text": shloka_text
            }

    # Group available meanings by kanda and sarga
    output_data = {}
    for shloka_id, meaning in MEANINGS.items():
        if shloka_id in shlokas:
            data = shlokas[shloka_id]
            kanda = data["kanda"]
            sarga = data["sarga"]

            if kanda not in output_data:
                output_data[kanda] = {}
            if sarga not in output_data[kanda]:
                output_data[kanda][sarga] = []

            output_data[kanda][sarga].append({
                "id": shloka_id,
                "text": data["text"],
                "meaning": meaning
            })

    # Create directories and files
    for kanda, sargas in output_data.items():
        dir_name = f"Kanda_{kanda}"
        os.makedirs(dir_name, exist_ok=True)

        for sarga, items in sargas.items():
            # sort items by id
            items.sort(key=lambda x: x["id"])

            file_path = os.path.join(dir_name, f"Sarga_{sarga}.md")
            with open(file_path, "w", encoding="utf-8") as f:
                for item in items:
                    f.write("**श्लोकः**\n")
                    f.write(item["text"] + "\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(item["meaning"] + "\n\n")

process_shlokas()
