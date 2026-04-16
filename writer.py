import os
import json
import argparse

def write_meanings(data_file):
    with open(data_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    for item in data:
        kanda = item['kanda']
        sarga = item['sarga']
        shloka_text = item['shloka_text']
        meaning_text = item['meaning_text']

        kanda_dir = f"Kanda_{kanda}"
        if not os.path.exists(kanda_dir):
            os.makedirs(kanda_dir)

        sarga_file = os.path.join(kanda_dir, f"Sarga_{sarga}.md")

        # Format the content
        content_to_append = (
            f"**श्लोकः**\n"
            f"{shloka_text}\n\n"
            f"**संस्कृतार्थः**\n"
            f"{meaning_text}\n\n"
        )

        with open(sarga_file, 'a', encoding='utf-8') as f:
            f.write(content_to_append)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Append shloka meanings to Sarga files.")
    parser.add_argument('data_file', help="JSON file containing the batch of meanings to write")
    args = parser.parse_args()

    write_meanings(args.data_file)
