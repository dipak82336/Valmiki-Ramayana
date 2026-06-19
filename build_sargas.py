import json
import os
import re
from pathlib import Path

# Load meanings
with open("meanings_db.json", "r", encoding="utf-8") as f:
    meanings = json.load(f)

# Ensure keys exist
if not meanings:
    print("No meanings found. Exiting.")
    exit()

# Parse all original .md files and build a dictionary of shlokas
shloka_dict = {}

shlokas_dir = Path("shlokas")
for filepath in shlokas_dir.glob("*.md"):
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()

    current_shloka_id = None
    current_shloka_lines = []

    for line in lines:
        line = line.strip()
        # Find ID line, e.g. ### R_1,001.001
        match = re.search(r"### (R_\d+,\d+\.\d+)", line)
        if match:
            if current_shloka_id:
                shloka_dict[current_shloka_id] = "\n".join(current_shloka_lines).strip()

            current_shloka_id = match.group(1)
            current_shloka_lines = []
        elif current_shloka_id and line and not line.startswith("---") and not line.startswith("###"):
            current_shloka_lines.append(line)

    # Add the last shloka from the file
    if current_shloka_id:
        shloka_dict[current_shloka_id] = "\n".join(current_shloka_lines).strip()

# Now create output directories and files based on meanings available
# We group meanings by kanda and sarga
sargas = {}

for shloka_id, meaning in meanings.items():
    # R_1,001.001 -> Kanda 1, Sarga 1
    match = re.match(r"R_(\d+),(\d+)\.\d+", shloka_id)
    if not match:
        continue

    kanda_num = int(match.group(1))
    sarga_num = int(match.group(2))

    if (kanda_num, sarga_num) not in sargas:
        sargas[(kanda_num, sarga_num)] = []

    if shloka_id in shloka_dict:
        sargas[(kanda_num, sarga_num)].append((shloka_id, shloka_dict[shloka_id], meaning))

# Write files
for (kanda_num, sarga_num), items in sargas.items():
    kanda_dir = f"Kanda_{kanda_num}"
    os.makedirs(kanda_dir, exist_ok=True)

    sarga_file = f"{kanda_dir}/Sarga_{sarga_num}.md"

    with open(sarga_file, "w", encoding="utf-8") as f:
        f.write(f"# काण्डम् {kanda_num}\n\n## सर्गः {sarga_num}\n\n")

        # Sort items by shloka_id to ensure order
        items.sort(key=lambda x: x[0])

        for shloka_id, shloka_text, meaning in items:
            f.write(f"### {shloka_id}\n\n")
            f.write(f"**श्लोकः**\n{shloka_text}\n\n")
            f.write(f"**संस्कृतार्थः**\n{meaning}\n\n")
            f.write("---\n\n")

print(f"Generated {len(sargas)} Sargas in corresponding Kanda directories based on {len(meanings)} translated shlokas.")
