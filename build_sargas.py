import json
import os
import glob

def load_shlokas():
    files = glob.glob('shlokas/*.md')
    shloka_texts = {}

    for filename in files:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()

        lines = content.split('\n')
        idx = 0
        while idx < len(lines):
            line = lines[idx]
            if line.startswith('### R_'):
                shloka_id = line.split(' ')[1].strip()
                shloka_text_lines = []
                idx += 1
                while idx < len(lines) and not lines[idx].startswith('---') and not lines[idx].startswith('### R_'):
                    if lines[idx].strip():
                        shloka_text_lines.append(lines[idx].strip())
                    idx += 1

                shloka_text = '\n'.join(shloka_text_lines)
                shloka_texts[shloka_id] = shloka_text
                continue
            idx += 1
    return shloka_texts

def main():
    with open('meanings_db.json', 'r', encoding='utf-8') as f:
        meanings = json.load(f)

    shloka_texts = load_shlokas()

    sarga_data = {}
    for shloka_id, data in meanings.items():
        kanda = data['kanda']
        sarga = data['sarga']
        meaning = data['meaning']
        text = shloka_texts.get(shloka_id, "")

        if kanda not in sarga_data:
            sarga_data[kanda] = {}
        if sarga not in sarga_data[kanda]:
            sarga_data[kanda][sarga] = []

        sarga_data[kanda][sarga].append({
            'id': shloka_id,
            'text': text,
            'meaning': meaning
        })

    for kanda, sargas in sarga_data.items():
        kanda_dir = f"Kanda_{kanda}"
        os.makedirs(kanda_dir, exist_ok=True)

        for sarga, shlokas in sargas.items():
            shlokas.sort(key=lambda x: x['id'])

            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

            with open(sarga_file, 'w', encoding='utf-8') as f:
                for shloka in shlokas:
                    f.write("**श्लोकः**\n")
                    f.write(f"{shloka['text']}\n\n")
                    f.write("**संस्कृतार्थः**\n")
                    f.write(f"{shloka['meaning']}\n\n")

if __name__ == '__main__':
    main()
