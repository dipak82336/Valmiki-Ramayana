import os
import json
import re
import glob

def parse_original_files(shlokas_dir):
    """
    Parses all markdown files in the shlokas directory and extracts shlokas
    by their unique 'R_' identifier.
    Returns a dictionary mapping R_id -> original shloka text.
    """
    shloka_map = {}

    # Matches markdown block pattern for a shloka
    # e.g.:
    # ### R_1,001.001
    #
    # तपःस्वाध्यायनिरतं तपस्वी वाग्विदां वरम् ।
    # नारदं परिपप्रच्छ वाल्मीकिर् मुनिपुंगवम् ॥ R_1,001.001

    file_paths = glob.glob(os.path.join(shlokas_dir, "*.md"))
    for file_path in file_paths:
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

            # Find all sections starting with ### R_
            # We want to capture the R_id and the lines that follow until the next --- or ###
            # Actually, a simpler way is to find lines ending with " R_..."
            # But the requirement asks us to preserve the original shloka text perfectly.
            # Let's extract based on the "### R_" headers.

            sections = re.split(r'###\s+(R_\d+,\d+\.\d+)', content)

            # sections[0] is everything before the first ### R_
            # Then sections[1] is the R_id, sections[2] is the content, etc.

            for i in range(1, len(sections), 2):
                r_id = sections[i].strip()
                shloka_content = sections[i+1]

                # Clean up the content (remove trailing --- and leading newlines)
                shloka_text_lines = []
                for line in shloka_content.splitlines():
                    line = line.strip()
                    if line == "---" or not line:
                        continue
                    shloka_text_lines.append(line)

                if shloka_text_lines:
                    shloka_map[r_id] = "\n".join(shloka_text_lines)

    return shloka_map

def build_sargas():
    """
    Reads the meanings database and original shlokas, and generates the output directory structure.
    """
    db_file = "meanings_db.json"
    if not os.path.exists(db_file):
        print(f"Database {db_file} not found.")
        return

    with open(db_file, "r", encoding="utf-8") as f:
        db = json.load(f)

    shloka_map = parse_original_files("shlokas")

    for kanda_num, sargas in db.items():
        kanda_dir = f"Kanda_{kanda_num}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga_num, shlokas in sargas.items():
            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga_num}.md")

            with open(sarga_file, "w", encoding="utf-8") as out_f:
                # Iterate through sorted R_ids to ensure correct order
                sorted_r_ids = sorted(shlokas.keys())
                for i, r_id in enumerate(sorted_r_ids):
                    original_shloka = shloka_map.get(r_id, f"[Original Shloka not found for {r_id}]")
                    meaning = shlokas[r_id]

                    # Formatting exactly as requested
                    out_f.write("**श्लोकः**\n")
                    out_f.write(original_shloka + "\n\n")
                    out_f.write("**संस्कृतार्थः**\n")
                    out_f.write(meaning + "\n")

                    if i < len(sorted_r_ids) - 1:
                        out_f.write("\n---\n\n")

if __name__ == "__main__":
    build_sargas()
