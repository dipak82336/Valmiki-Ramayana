import os
import glob
import re
import json

def parse_files():
    shlokas = {}
    kanda = None
    sarga = None
    shloka_id = None
    current_shloka_lines = []

    for file in sorted(glob.glob("shlokas/*.md")):
        with open(file, "r") as f:
            for line in f:
                line = line.strip()
                if line.startswith("# काण्डम्"):
                    kanda = int(line.replace("# काण्डम्", "").strip())
                elif line.startswith("## सर्गः"):
                    sarga = int(line.replace("## सर्गः", "").strip())
                elif line.startswith("### R_"):
                    if shloka_id and current_shloka_lines:
                        shlokas[shloka_id] = {
                            "kanda": kanda,
                            "sarga": sarga,
                            "text": "\n".join(current_shloka_lines)
                        }
                    shloka_id = line.replace("### ", "").strip()
                    current_shloka_lines = []
                elif shloka_id and line and not line.startswith("---") and not line.startswith("#"):
                    current_shloka_lines.append(line)

            if shloka_id and current_shloka_lines:
                shlokas[shloka_id] = {
                    "kanda": kanda,
                    "sarga": sarga,
                    "text": "\n".join(current_shloka_lines)
                }
                shloka_id = None
                current_shloka_lines = []

    with open("extracted_shlokas.json", "w") as f:
        json.dump(shlokas, f, indent=2, ensure_ascii=False)

if __name__ == "__main__":
    parse_files()
