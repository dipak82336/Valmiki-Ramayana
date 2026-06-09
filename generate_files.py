import json
import os
import glob
import re

def main():
    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings_db = json.load(f)

    # Parse original MD files on the fly
    shlokas_db = {}
    md_files = glob.glob("shlokas/*.md")
    for md_file in md_files:
        with open(md_file, "r", encoding="utf-8") as f:
            content = f.read()

        parts = content.split("### R_")
        for part in parts[1:]:
            lines = part.strip().split('\n')
            if not lines: continue
            id_part = lines[0].strip()
            full_id = "R_" + id_part

            shloka_lines = []
            for line in lines[1:]:
                if line.startswith('---'):
                    break
                if line.strip():
                    shloka_lines.append(line.strip())

            shloka_text = '\n'.join(shloka_lines)
            shlokas_db[full_id] = shloka_text

    kanda_sarga_content = {}

    for full_id, meaning in meanings_db.items():
        if full_id not in shlokas_db:
            print(f"Warning: {full_id} not found in parsed shlokas.")
            continue

        shloka_text = shlokas_db[full_id]

        m = re.match(r"R_(\d+),(\d+)\.\d+", full_id)
        if m:
            kanda = int(m.group(1))
            sarga = int(m.group(2))
        else:
            print(f"Warning: could not parse {full_id}")
            continue

        key = (kanda, sarga)
        if key not in kanda_sarga_content:
            kanda_sarga_content[key] = []

        formatted_entry = f"**श्लोकः**\n{shloka_text}\n\n**संस्कृतार्थः**\n{meaning}\n"
        kanda_sarga_content[key].append((full_id, formatted_entry))

    for (kanda, sarga), entries in kanda_sarga_content.items():
        entries.sort(key=lambda x: x[0])

        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)
        file_path = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

        with open(file_path, 'w', encoding='utf-8') as f:
            content = "\n\n".join(entry[1] for entry in entries)
            f.write(content + "\n")

        print(f"Written {len(entries)} shlokas to {file_path}")

if __name__ == "__main__":
    main()
