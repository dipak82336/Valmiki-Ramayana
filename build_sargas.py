import json
import os

def build_sargas():
    # Load the parsed shlokas and the generated meanings
    with open('all_shlokas.json', 'r', encoding='utf-8') as f:
        all_shlokas = json.load(f)

    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings_db = json.load(f)

    # Organize data by Kanda and Sarga for the translated shlokas
    structured_data = {}

    for shloka_id, meaning in meanings_db.items():
        if shloka_id not in all_shlokas:
            continue

        shloka_info = all_shlokas[shloka_id]
        kanda = shloka_info['kanda']
        sarga = shloka_info['sarga']
        text = shloka_info['text']

        if kanda not in structured_data:
            structured_data[kanda] = {}
        if sarga not in structured_data[kanda]:
            structured_data[kanda][sarga] = []

        structured_data[kanda][sarga].append({
            'id': shloka_id,
            'text': text,
            'meaning': meaning
        })

    # Sort and write files
    for kanda, sargas in structured_data.items():
        kanda_dir = f'Kanda_{kanda}'
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, shlokas in sargas.items():
            # Sort by shloka ID to ensure correct order
            shlokas.sort(key=lambda x: x['id'])

            sarga_filepath = os.path.join(kanda_dir, f'Sarga_{sarga}.md')

            with open(sarga_filepath, 'w', encoding='utf-8') as f:
                for idx, shloka in enumerate(shlokas):
                    f.write('**श्लोकः**\n')
                    f.write(f'{shloka["text"]}\n\n')
                    f.write('**संस्कृतार्थः**\n')
                    f.write(f'{shloka["meaning"]}\n')

                    if idx < len(shlokas) - 1:
                        f.write('\n')

if __name__ == '__main__':
    build_sargas()
