import os
import glob
import re

# This script parses the original markdown files to extract Kandas, Sargas, and Shlokas.
# It can be used to set up the directories or write the output files dynamically.

def get_all_shlokas():
    input_files = glob.glob('shlokas/*.md')
    dataset = {}

    for file in input_files:
        with open(file, 'r') as f:
            content = f.read()

        # Very basic parsing logic demonstration.
        kandas = re.split(r'# काण्डम् (\d+)', content)
        for i in range(1, len(kandas), 2):
            kanda_num = kandas[i]
            kanda_content = kandas[i+1]

            sargas = re.split(r'## सर्गः (\d+)', kanda_content)
            for j in range(1, len(sargas), 2):
                sarga_num = sargas[j]
                sarga_content = sargas[j+1]

                blocks = sarga_content.split('\n---\n')
                shlokas = []
                for block in blocks:
                    if block.strip():
                        shloka_text = re.sub(r'### R_[^\n]+\n', '', block).strip()
                        if shloka_text:
                            shlokas.append(shloka_text)

                if kanda_num not in dataset:
                    dataset[kanda_num] = {}
                dataset[kanda_num][sarga_num] = shlokas

    return dataset

if __name__ == "__main__":
    data = get_all_shlokas()
    print(f"Parsed {len(data)} Kandas.")
    for k, sargas in data.items():
        print(f"Kanda {k} has {len(sargas)} Sargas parsed.")
        # os.makedirs(f'Kanda_{k}', exist_ok=True) # Directory creation is deferred to generation phase.
