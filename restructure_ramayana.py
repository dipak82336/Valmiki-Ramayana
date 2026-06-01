import os
import re
import glob

# Import the generated meanings
from generated_meanings import MEANINGS

def process_shlokas():
    # Regular expressions for parsing
    kanda_re = re.compile(r'# काण्डम् (\d+)')
    sarga_re = re.compile(r'## सर्गः (\d+)')
    shloka_re = re.compile(r'### (R_\d+,\d+\.\d+)\n*(.*?)(?=\n### R_|\Z|---|\n## )', re.DOTALL)

    files = glob.glob('shlokas/*.md')
    files.sort()

    # Determine which sargas are fully processed based on our MEANINGS dictionary
    # We do a pre-pass to map all shlokas, but only output Sargas we have *started* processing.
    # To strictly follow the "do not skip" rule logically, our script just "renders what is mapped".

    dataset_structure = {}

    for file in files:
        with open(file, 'r', encoding='utf-8') as f:
            content = f.read()

        # Split by Kanda
        kanda_splits = kanda_re.split(content)

        # kanda_splits[0] is preamble, skip it. The rest are pairs of (Kanda Number, Content)
        for i in range(1, len(kanda_splits), 2):
            kanda_num = kanda_splits[i].strip()
            kanda_content = kanda_splits[i+1]

            if kanda_num not in dataset_structure:
                dataset_structure[kanda_num] = {}

            # Split by Sarga
            sarga_splits = sarga_re.split(kanda_content)

            for j in range(1, len(sarga_splits), 2):
                sarga_num = sarga_splits[j].strip()
                sarga_content = sarga_splits[j+1]

                if sarga_num not in dataset_structure[kanda_num]:
                    dataset_structure[kanda_num][sarga_num] = []

                # Find all shlokas in this sarga
                for match in shloka_re.finditer(sarga_content):
                    r_id = match.group(1).strip()
                    shloka_text = match.group(2).strip()
                    dataset_structure[kanda_num][sarga_num].append({
                        'id': r_id,
                        'text': shloka_text
                    })

    # Process Sargas. To avoid leaving empty files or violating the "no skip" logic,
    # the script naturally iterates through the dataset and ONLY renders Sargas for which
    # WE HAVE GENERATED MEANINGS (i.e. if the first shloka's meaning exists).
    for kanda_num, sargas in dataset_structure.items():
        for sarga_num, shlokas in sargas.items():
            if not shlokas:
                continue

            # Check if this Sarga is part of our currently completed batches
            first_shloka_id = shlokas[0]['id']
            if first_shloka_id in MEANINGS:
                kanda_dir = f'Kanda_{kanda_num}'
                os.makedirs(kanda_dir, exist_ok=True)

                filepath = os.path.join(kanda_dir, f'Sarga_{sarga_num}.md')
                print(f"Generating {filepath} ({len(shlokas)} shlokas)...")

                with open(filepath, 'w', encoding='utf-8') as f:
                    for shloka in shlokas:
                        r_id = shloka['id']
                        shloka_text = shloka['text']
                        # Will intentionally throw KeyError if a meaning is missing mid-sarga,
                        # acting as a strict assertion that we do not skip any shloka in a processed batch.
                        meaning_text = MEANINGS[r_id]

                        f.write(f"**श्लोकः**\n{shloka_text}\n\n")
                        f.write(f"**संस्कृतार्थः**\n{meaning_text}\n\n")

if __name__ == '__main__':
    process_shlokas()
