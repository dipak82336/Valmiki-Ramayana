import json
import os

with open('shlokas_db.json', 'r', encoding='utf-8') as f:
    shlokas = json.load(f)

with open('meanings_db.json', 'r', encoding='utf-8') as f:
    meanings = json.load(f)

# Group meanings by kanda and sarga
sargas_data = {}
for sid, meaning in meanings.items():
    if sid not in shlokas:
        continue
    kanda = shlokas[sid]['kanda']
    sarga = shlokas[sid]['sarga']
    text = shlokas[sid]['text']

    kanda_dir = f"Kanda_{kanda}"
    sarga_file = f"Sarga_{sarga}.md"

    if kanda_dir not in sargas_data:
        sargas_data[kanda_dir] = {}
    if sarga_file not in sargas_data[kanda_dir]:
        sargas_data[kanda_dir][sarga_file] = []

    sargas_data[kanda_dir][sarga_file].append({
        'id': sid,
        'text': text,
        'meaning': meaning
    })

# Write the markdown files
for kanda_dir, sargas in sargas_data.items():
    os.makedirs(kanda_dir, exist_ok=True)
    for sarga_file, items in sargas.items():
        # Sort items by id to maintain order
        items.sort(key=lambda x: x['id'])

        filepath = os.path.join(kanda_dir, sarga_file)
        with open(filepath, 'w', encoding='utf-8') as f:
            for i, item in enumerate(items):
                f.write("**श्लोकः**\n")
                f.write(f"{item['text']}\n\n")
                f.write("**संस्कृतार्थः**\n")
                f.write(f"{item['meaning']}\n")

                if i < len(items) - 1:
                    f.write("\n")

print("Target directories and files built.")
