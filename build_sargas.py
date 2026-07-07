import json
import os

def main():
    # Load all extracted shlokas
    with open('extracted_shlokas.json', 'r', encoding='utf-8') as f:
        shlokas_list = json.load(f)

    # Map extracted shlokas by ID for easy lookup
    shlokas_map = {s['id']: s for s in shlokas_list}

    # Load completed meanings database
    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings_db = json.load(f)

    # We want to group by Kanda and Sarga to write to files properly
    kanda_sarga_content = {}

    for shloka_id, meaning in meanings_db.items():
        if shloka_id in shlokas_map:
            shloka_data = shlokas_map[shloka_id]
            kanda = shloka_data['kanda']
            sarga = shloka_data['sarga']
            text = shloka_data['text']

            key = (kanda, sarga)
            if key not in kanda_sarga_content:
                kanda_sarga_content[key] = []

            content = f"**श्लोकः**\n{text}\n\n**संस्कृतार्थः**\n{meaning}\n"
            # Keep original order by preserving ID (for simple sorting)
            kanda_sarga_content[key].append((shloka_id, content))

    # Write files
    for (kanda, sarga), contents in kanda_sarga_content.items():
        dir_name = f"Kanda_{kanda}"
        os.makedirs(dir_name, exist_ok=True)

        file_path = os.path.join(dir_name, f"Sarga_{sarga}.md")

        # Sort by shloka ID so they appear in order
        contents.sort(key=lambda x: x[0])

        with open(file_path, 'w', encoding='utf-8') as f:
            for _, content in contents:
                f.write(content + "\n")

if __name__ == '__main__':
    main()
