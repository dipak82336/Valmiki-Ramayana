import json
import os
import re
import glob

def load_meanings():
    try:
        with open('meanings_db.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def extract_shlokas():
    shlokas_dict = {}
    files = glob.glob('shlokas/*.md')
    for f in files:
        with open(f, 'r', encoding='utf-8') as fp:
            content = fp.read()

        matches = re.findall(r'### (R_(\d+),(\d+)\.(\d+[a-z]?))\s*\n+(.*?)(?=\n+---|\Z)', content, re.DOTALL)
        for m in matches:
            uid = m[0]
            kanda = int(m[1])
            sarga = int(m[2])
            shloka_num = m[3]
            text = m[4].strip()

            # clean up the text from trailing " || R_..."
            text = re.sub(r'॥\s*R_.*', '॥', text)

            if uid not in shlokas_dict:
                shlokas_dict[uid] = {
                    'kanda': kanda,
                    'sarga': sarga,
                    'shloka_num': shloka_num,
                    'text': text
                }
    return shlokas_dict

def main():
    meanings = load_meanings()
    shlokas_dict = extract_shlokas()

    # We group by Kanda and Sarga to generate files.
    # Only generate files for Sargas that have at least one meaning in the DB.
    # We will iterate through the meanings DB so we don't write empty/unprocessed files.

    sarga_data = {}
    for uid, meaning in meanings.items():
        if uid in shlokas_dict:
            shloka = shlokas_dict[uid]
            kanda = shloka['kanda']
            sarga = shloka['sarga']

            key = (kanda, sarga)
            if key not in sarga_data:
                sarga_data[key] = []

            sarga_data[key].append({
                'uid': uid,
                'shloka_num': shloka['shloka_num'],
                'text': shloka['text'],
                'meaning': meaning
            })

    for (kanda, sarga), shloka_list in sarga_data.items():
        # sort by shloka_num. Careful with strings like '001', '002', '002a'
        shloka_list.sort(key=lambda x: x['shloka_num'])

        dir_name = f"Kanda_{kanda}"
        os.makedirs(dir_name, exist_ok=True)

        file_name = f"{dir_name}/Sarga_{sarga}.md"

        with open(file_name, 'w', encoding='utf-8') as f:
            for s in shloka_list:
                f.write(f"**श्लोकः**\n{s['text']}\n\n**संस्कृतार्थः**\n{s['meaning']}\n\n---\n\n")

if __name__ == "__main__":
    main()
