import os
import re
import glob
from meanings_db import MEANINGS

SHLOKAS_DIR = "shlokas"

def parse_markdown_files():
    parsed_shlokas = {}

    # We use a pattern to capture headers or specific shloka formats
    kanda_pattern = re.compile(r'^#\s*काण्डम्\s*(\d+)')
    sarga_pattern = re.compile(r'^##\s*सर्गः\s*(\d+)')
    shloka_id_pattern = re.compile(r'^###\s*(R_\d+,\d+\.\d+)')

    current_kanda = None
    current_sarga = None
    current_shloka_id = None
    current_shloka_text = []

    files = glob.glob(os.path.join(SHLOKAS_DIR, "*.md"))

    for file_path in files:
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                kanda_match = kanda_pattern.match(line)
                if kanda_match:
                    current_kanda = int(kanda_match.group(1))
                    continue

                sarga_match = sarga_pattern.match(line)
                if sarga_match:
                    current_sarga = int(sarga_match.group(1))
                    continue

                shloka_id_match = shloka_id_pattern.match(line)
                if shloka_id_match:
                    # Save previous shloka if exists
                    if current_shloka_id and current_shloka_text:
                        parsed_shlokas[current_shloka_id] = {
                            "kanda": current_kanda,
                            "sarga": current_sarga,
                            "text": "".join(current_shloka_text).strip()
                        }

                    current_shloka_id = shloka_id_match.group(1)
                    current_shloka_text = []
                    continue

                # If we are inside a shloka block
                if current_shloka_id and line.strip() and not line.startswith("---") and not line.startswith("#"):
                    # Only collect lines that don't match the shloka ID again (the repetitive ID at the end of some lines)
                    if not line.strip().endswith(current_shloka_id):
                        current_shloka_text.append(line)
                    else:
                        # Sometimes the ID is at the end of the text line, remove it
                        clean_line = line.replace(current_shloka_id, "").strip()
                        if clean_line:
                            current_shloka_text.append(clean_line + "\n")

            # Save the last shloka in the file
            if current_shloka_id and current_shloka_text:
                parsed_shlokas[current_shloka_id] = {
                    "kanda": current_kanda,
                    "sarga": current_sarga,
                    "text": "".join(current_shloka_text).strip()
                }

                current_shloka_id = None
                current_shloka_text = []

    return parsed_shlokas

def generate_output(parsed_shlokas):
    # Group by Kanda and Sarga for output writing
    # Only process shlokas that exist in MEANINGS
    output_structure = {}

    for shloka_id, meaning in MEANINGS.items():
        if shloka_id in parsed_shlokas:
            data = parsed_shlokas[shloka_id]
            kanda = data["kanda"]
            sarga = data["sarga"]
            text = data["text"]

            if kanda not in output_structure:
                output_structure[kanda] = {}
            if sarga not in output_structure[kanda]:
                output_structure[kanda][sarga] = []

            output_structure[kanda][sarga].append({
                "id": shloka_id,
                "text": text,
                "meaning": meaning
            })

    # Write output structure to files
    for kanda, sargas in output_structure.items():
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

if __name__ == "__main__":
    parsed_shlokas = parse_markdown_files()
    generate_output(parsed_shlokas)
    print("Generation complete.")
