import re
import glob
import os
from meanings_db import MEANINGS

def main():
    shlokas_dict = {}

    # Read all original shloka markdown files
    for filepath in glob.glob("shlokas/*.md"):
        with open(filepath, "r", encoding="utf-8") as f:
            content = f.read()

        # Match shloka ID, Kanda, Sarga, and original text
        matches = re.findall(r'### (R_(\d+),(\d+)\.\d+)\s*\n+(.*?)(?=\n+---|\n+###|$)', content, re.DOTALL)
        for r_id, kanda, sarga, text in matches:
            if r_id in MEANINGS:
                kanda_num = int(kanda)
                sarga_num = int(sarga)

                kanda_dir = f"Kanda_{kanda_num}"
                sarga_file = f"Sarga_{sarga_num}.md"

                if kanda_dir not in shlokas_dict:
                    shlokas_dict[kanda_dir] = {}
                if sarga_file not in shlokas_dict[kanda_dir]:
                    shlokas_dict[kanda_dir][sarga_file] = []

                shlokas_dict[kanda_dir][sarga_file].append((r_id, text.strip()))

    # Create directories and files
    for kanda_dir, sargas in shlokas_dict.items():
        os.makedirs(kanda_dir, exist_ok=True)
        for sarga_file, shlokas in sargas.items():
            filepath = os.path.join(kanda_dir, sarga_file)

            # Sort by R_id to maintain the correct order
            shlokas.sort(key=lambda x: x[0])

            with open(filepath, "w", encoding="utf-8") as f:
                for idx, (r_id, text) in enumerate(shlokas):
                    f.write("**श्लोकः**\n")
                    f.write(text + "\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(MEANINGS[r_id])
                    # Add newlines between shlokas but not after the last one
                    if idx < len(shlokas) - 1:
                        f.write("\n\n")

if __name__ == "__main__":
    main()
