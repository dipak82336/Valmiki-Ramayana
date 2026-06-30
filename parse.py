import os
import re
import json

def parse_files():
    data = {}
    shlokas_dir = 'shlokas'
    files = [f for f in os.listdir(shlokas_dir) if f.endswith('.md')]

    for filename in sorted(files):
        filepath = os.path.join(shlokas_dir, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        kanda_match = None
        sarga_match = None

        lines = content.split('\n')

        current_kanda = None
        current_sarga = None
        current_shloka_id = None
        current_shloka_text = []

        for line in lines:
            line_stripped = line.strip()

            # Check for Kanda
            k_match = re.match(r'^#\s+काण्डम्\s+(\d+)', line_stripped)
            if k_match:
                current_kanda = int(k_match.group(1))
                continue

            # Check for Sarga
            s_match = re.match(r'^##\s+सर्गः\s+(\d+)', line_stripped)
            if s_match:
                current_sarga = int(s_match.group(1))
                continue

            # Check for Shloka ID
            sh_match = re.match(r'^###\s+(R_[0-9,\.]+)', line_stripped)
            if sh_match:
                # Save previous shloka if exists
                if current_shloka_id and current_shloka_text:
                    data[current_shloka_id] = {
                        'kanda': current_kanda,
                        'sarga': current_sarga,
                        'text': '\n'.join(current_shloka_text).strip()
                    }

                current_shloka_id = sh_match.group(1)
                current_shloka_text = []
                continue

            # Accumulate Shloka text
            if current_shloka_id:
                if line_stripped == '---':
                    # End of shloka
                    if current_shloka_text:
                        data[current_shloka_id] = {
                            'kanda': current_kanda,
                            'sarga': current_sarga,
                            'text': '\n'.join(current_shloka_text).strip()
                        }
                    current_shloka_id = None
                    current_shloka_text = []
                elif line_stripped != '':
                    current_shloka_text.append(line_stripped)

        # Save last shloka if exists
        if current_shloka_id and current_shloka_text:
            data[current_shloka_id] = {
                'kanda': current_kanda,
                'sarga': current_sarga,
                'text': '\n'.join(current_shloka_text).strip()
            }

    with open('parsed_data.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

if __name__ == '__main__':
    parse_files()
