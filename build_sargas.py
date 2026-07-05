import json
import os

with open('extracted_shlokas.json', 'r', encoding='utf-8') as f:
    shlokas = json.load(f)

with open('meanings_db.json', 'r', encoding='utf-8') as f:
    meanings = json.load(f)

# Group shlokas by Kanda and Sarga for those that have meanings
# To follow the batch processing rule, we only process and output Sargas
# that have generated meanings. This ensures we don't output placeholders.
sargas = {}

for shloka in shlokas:
    if shloka['id'] in meanings:
        key = (shloka['kanda'], shloka['sarga'])
        if key not in sargas:
            sargas[key] = []
        sargas[key].append(shloka)

for (kanda, sarga), shlokas_in_sarga in sargas.items():
    kanda_dir = f"Kanda_{kanda}"
    os.makedirs(kanda_dir, exist_ok=True)

    file_path = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

    with open(file_path, 'w', encoding='utf-8') as f:
        for shloka in shlokas_in_sarga:
            f.write("**श्लोकः**\n")
            f.write(shloka['text'] + "\n\n")
            f.write("**संस्कृतार्थः**\n")
            f.write(meanings[shloka['id']] + "\n\n")

print("Finished generating files.")
