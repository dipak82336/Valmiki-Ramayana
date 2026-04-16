import os
import re
import glob

def parse_files():
    input_files = sorted(glob.glob("shlokas/*.md"))

    current_kanda = None
    current_sarga = None

    kanda_pattern = re.compile(r"^# काण्डम् (\d+)")
    sarga_pattern = re.compile(r"^## सर्गः (\d+)")
    shloka_header_pattern = re.compile(r"^### R_")

    for filename in input_files:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        i = 0
        while i < len(lines):
            line = lines[i].strip()

            k_match = kanda_pattern.match(line)
            if k_match:
                current_kanda = k_match.group(1)
                i += 1
                continue

            s_match = sarga_pattern.match(line)
            if s_match:
                current_sarga = s_match.group(1)
                # Create directory and file
                if current_kanda and current_sarga:
                    dir_path = f"Kanda_{current_kanda}"
                    os.makedirs(dir_path, exist_ok=True)
                    # We might want to clear the file if we are encountering it for the first time
                    # But sargas might be split across files? Usually they are sequential.
                i += 1
                continue

            if shloka_header_pattern.match(line):
                # We found a shloka header
                shloka_lines = []
                i += 1
                while i < len(lines) and not lines[i].strip().startswith("---") and not lines[i].strip().startswith("### R_"):
                    if lines[i].strip():
                        shloka_lines.append(lines[i].strip())
                    i += 1

                shloka_text = "\n".join(shloka_lines)

                if current_kanda and current_sarga and shloka_text:
                    dir_path = f"Kanda_{current_kanda}"
                    os.makedirs(dir_path, exist_ok=True)
                    file_path = f"{dir_path}/Sarga_{current_sarga}.md"

                    with open(file_path, "a", encoding="utf-8") as out_f:
                        out_f.write("**श्लोकः**\n")
                        out_f.write(shloka_text + "\n\n")
                        out_f.write("**संस्कृतार्थः**\n\n\n")
                continue

            i += 1

if __name__ == "__main__":
    parse_files()
