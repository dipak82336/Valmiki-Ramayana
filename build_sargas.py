import json
import os
import re

def process_shlokas():
    # Load meanings database
    try:
        with open('meanings_db.json', 'r', encoding='utf-8') as f:
            meanings = json.load(f)
    except FileNotFoundError:
        print("meanings_db.json not found.")
        return

    # To group processed shlokas by Kanda and Sarga
    # Structure: {kanda_num: {sarga_num: [ (shloka_text, shloka_id, meaning), ... ]}}
    output_data = {}

    # Read all markdown files in the shlokas directory
    shlokas_dir = 'shlokas'
    if not os.path.exists(shlokas_dir):
        print(f"{shlokas_dir} directory not found.")
        return

    for filename in os.listdir(shlokas_dir):
        if not filename.endswith('.md'):
            continue

        filepath = os.path.join(shlokas_dir, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # Regex to find shloka blocks.
        # It looks for "### R_K,SSS.NNN", then captures the shloka text until the next "---" or "###"
        # We need a robust regex to capture the shloka.
        # Format:
        # ### R_1,001.001
        #
        # तपःस्वाध्यायनिरतं तपस्वी वाग्विदां वरम् ।
        # नारदं परिपप्रच्छ वाल्मीकिर् मुनिपुंगवम् ॥ R_1,001.001

        # Regex explanation:
        # ### (R_(\d+),(\d+)\.(\d+)) matches the header and extracts Kanda, Sarga, Shloka numbers
        # (.*?)(?=\n###|\n---|\Z) matches the shloka text non-greedily until the next header, separator or EOF

        matches = re.finditer(r'###\s+(R_(\d+),(\d+)\.(\d+))\s*\n(.*?)(?=\n###|\n---|\Z)', content, re.DOTALL)

        for match in matches:
            shloka_id = match.group(1).strip()
            kanda_str = match.group(2)
            sarga_str = match.group(3)
            shloka_text_raw = match.group(5).strip()

            # Check if this shloka is in our meanings database
            if shloka_id in meanings:
                kanda_num = int(kanda_str)
                sarga_num = int(sarga_str)
                meaning = meanings[shloka_id]

                # Ensure the data structure exists
                if kanda_num not in output_data:
                    output_data[kanda_num] = {}
                if sarga_num not in output_data[kanda_num]:
                    output_data[kanda_num][sarga_num] = []

                output_data[kanda_num][sarga_num].append((shloka_text_raw, shloka_id, meaning))

    # Write the output files dynamically based on processed data
    for kanda_num, sargas in output_data.items():
        kanda_dir = f"Kanda_{kanda_num}"
        if not os.path.exists(kanda_dir):
            os.makedirs(kanda_dir)

        for sarga_num, shlokas_list in sargas.items():
            sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga_num}.md")

            # We want to append if the file exists and we are doing partial batches,
            # but for simplicity of this script building everything from DB, we rewrite or append based on logic.
            # Let's read existing content if we want to append, or just overwrite if we process Sarga by Sarga.
            # Since the db can contain multiple shlokas for a sarga, we can just sort them and write.
            # Shlokas list has tuples: (text, id, meaning)
            # Let's sort by shloka_id to ensure correct order
            shlokas_list.sort(key=lambda x: x[1])

            with open(sarga_file, 'w', encoding='utf-8') as f:
                for text, sid, meaning in shlokas_list:
                    f.write(f"**श्लोकः**\n")
                    f.write(f"{text}\n\n")
                    f.write(f"**संस्कृतार्थः**\n")
                    f.write(f"{meaning}\n\n")
                    f.write("---\n\n")

    print("Finished building Sargas from meanings database.")

if __name__ == '__main__':
    process_shlokas()
