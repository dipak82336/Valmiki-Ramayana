import json
import os

def build_files():
    with open('parsed_data.json', 'r', encoding='utf-8') as f:
        parsed_data = json.load(f)

    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings_db = json.load(f)

    # Group shlokas by kanda and sarga
    files_to_write = {}

    for shloka_id, meaning in meanings_db.items():
        if shloka_id in parsed_data:
            data = parsed_data[shloka_id]
            kanda = data['kanda']
            sarga = data['sarga']
            original_text = data['text']

            filepath = f"Kanda_{kanda}/Sarga_{sarga}.md"

            if filepath not in files_to_write:
                files_to_write[filepath] = []

            files_to_write[filepath].append({
                'id': shloka_id,
                'original': original_text,
                'meaning': meaning
            })

    # Write the files
    for filepath, shlokas in files_to_write.items():
        # Ensure directory exists
        os.makedirs(os.path.dirname(filepath), exist_ok=True)

        # Sort shlokas by ID (assuming lexicographical sorting is fine for 'R_1,001.001' style)
        # Or just keep order since they probably came from the ordered meanings_db
        # We'll just sort by ID to be safe
        shlokas.sort(key=lambda x: x['id'])

        with open(filepath, 'w', encoding='utf-8') as f:
            for shloka in shlokas:
                f.write(f"**श्लोकः**\n")
                f.write(f"{shloka['original']}\n\n")
                f.write(f"**संस्कृतार्थः**\n")
                f.write(f"{shloka['meaning']}\n\n")

if __name__ == '__main__':
    build_files()
