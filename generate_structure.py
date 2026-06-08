import os
import re
import glob
from meanings_db import MEANINGS

def load_shlokas():
    shloka_dict = {}

    # Pattern to find the R_id and the Shloka text
    # e.g., ### R_1,001.001\n\ntext\n\n---
    pattern = re.compile(r"### (R_\d+,\d+\.\d+)\n+(.*?)(?=\n*---|\n*### |\Z)", re.DOTALL)

    for filepath in glob.glob("shlokas/*.md"):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            matches = pattern.findall(content)
            for r_id, shloka_text in matches:
                # Clean up the text by stripping extra spaces/newlines
                shloka_dict[r_id] = shloka_text.strip()

    return shloka_dict

def main():
    shlokas = load_shlokas()

    # Kanda and Sarga tracking so we append appropriately
    # We will clear files before the first append for a clean run if desired.
    # To keep it simple, we'll store contents in memory and write at the end.

    output_files = {}

    # Iterate through our database of completed meanings
    for r_id, meaning in MEANINGS.items():
        if r_id not in shlokas:
            print(f"Warning: {r_id} not found in source markdown files!")
            continue

        original_shloka = shlokas[r_id]

        # Extract kanda and sarga from R_id. Example: R_1,001.001
        # Kanda is the first digit after R_
        # Sarga is the digits after comma before period.

        match = re.match(r"R_(\d+),(\d+)\.\d+", r_id)
        if not match:
            print(f"Warning: Failed to parse {r_id}")
            continue

        kanda_num = int(match.group(1))
        sarga_num = int(match.group(2))

        dir_name = f"Kanda_{kanda_num}"
        file_name = f"{dir_name}/Sarga_{sarga_num}.md"

        content_block = f"**श्लोकः**\n{original_shloka}\n\n**संस्कृतार्थः**\n{meaning}\n\n"

        if file_name not in output_files:
            output_files[file_name] = []

        output_files[file_name].append(content_block)

    for filepath, blocks in output_files.items():
        dir_name = os.path.dirname(filepath)
        os.makedirs(dir_name, exist_ok=True)

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("".join(blocks))

    print(f"Processed {len(MEANINGS)} shlokas into {len(output_files)} Sarga files.")

if __name__ == "__main__":
    main()
