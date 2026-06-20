import re
import glob
import json

def parse_files():
    files = glob.glob('shlokas/*.md')
    shlokas = {}

    kanda_re = re.compile(r'# काण्डम् (\d+)')
    sarga_re = re.compile(r'## सर्गः (\d+)')
    shloka_id_re = re.compile(r'### (R_\d+,\d+\.\d+[a-z]*)')

    for f in sorted(files):
        with open(f, 'r', encoding='utf-8') as file:
            content = file.read()

            current_kanda = None
            current_sarga = None

            lines = content.split('\n')

            i = 0
            while i < len(lines):
                line = lines[i].strip()
                k_match = kanda_re.search(line)
                if k_match:
                    current_kanda = k_match.group(1)
                    i += 1
                    continue

                s_match = sarga_re.search(line)
                if s_match:
                    current_sarga = s_match.group(1)
                    i += 1
                    continue

                sh_match = shloka_id_re.search(line)
                if sh_match:
                    shloka_id = sh_match.group(1)
                    shloka_text = []
                    i += 1
                    while i < len(lines):
                        if lines[i].strip().startswith('---') or lines[i].strip().startswith('### ') or lines[i].strip().startswith('## ') or lines[i].strip().startswith('# '):
                            break
                        if lines[i].strip() != '':
                            shloka_text.append(lines[i].strip())
                        i += 1

                    shlokas[shloka_id] = {
                        'kanda': current_kanda,
                        'sarga': current_sarga,
                        'text': '\n'.join(shloka_text).strip()
                    }
                    continue

                i += 1

    return shlokas

s = parse_files()
print(f"Total parsed shlokas: {len(s)}")

with open('shlokas_db.json', 'w', encoding='utf-8') as f:
    json.dump(s, f, ensure_ascii=False, indent=2)
print("Saved to shlokas_db.json")
