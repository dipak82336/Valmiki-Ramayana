import os
import re
import json

def extract():
    input_file = "shlokas/sa_rAmAyaNa_artha_0001-1000.md"

    with open(input_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    kanda = None
    sarga = None
    shloka_id = None
    shloka_lines = []

    shlokas = []

    for line in lines:
        line_stripped = line.strip()

        m_kanda = re.match(r'^#\s*काण्डम्\s+(\d+)', line_stripped)
        if m_kanda:
            kanda = int(m_kanda.group(1))
            continue

        m_sarga = re.match(r'^##\s*सर्गः\s+(\d+)', line_stripped)
        if m_sarga:
            sarga = int(m_sarga.group(1))
            continue

        m_id = re.match(r'^###\s+(R_\d+,\d+\.\d+)', line_stripped)
        if m_id:
            if shloka_id and shloka_lines:
                shlokas.append({
                    "kanda": kanda,
                    "sarga": sarga,
                    "id": shloka_id,
                    "text": "\n".join(shloka_lines).strip()
                })
                if len(shlokas) >= 2:
                    break
            shloka_id = m_id.group(1)
            shloka_lines = []
            continue

        if shloka_id and line_stripped and not line_stripped.startswith('---'):
            shloka_lines.append(line_stripped)

    if shloka_id and shloka_lines and len(shlokas) < 2:
        shlokas.append({
            "kanda": kanda,
            "sarga": sarga,
            "id": shloka_id,
            "text": "\n".join(shloka_lines).strip()
        })

    with open("extracted_shlokas.json", "w", encoding='utf-8') as f:
        json.dump(shlokas, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    extract()
