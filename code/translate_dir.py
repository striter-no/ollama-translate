import argparse
import translator as tr
import os

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dir", type=str, help="Path to the dir with pages to translate", required=True)
    parser.add_argument("--to", type=str, help="Language of the translated page", required=True)
    parser.add_argument("--out", type=str, help="Base directory for translated files (e.g., 'translated')", default=None)
    parser.add_argument("--ext", type=str, help="Extension of the files to translate", default="md")
    parser.add_argument("--model", type=str, help="Ollama model to use for translations", default="qwen2.5:7b")
    parser.add_argument("--host", type=str, help="Address for ollama server", default="http://localhost:11434")
    parser.add_argument("--skip", type=str, help="File with dirs or files to skip for translation", required=False)

    args = parser.parse_args()
    start_dir = os.path.abspath(args.dir)
    skip_path = args.skip

    skip = []
    if skip_path is not None:
        with open(skip_path, 'r', encoding='utf-8') as f:
            skip = [line.strip() for line in f if line.strip()]
        print(f"[main] loaded {len(skip)} skip entries")

    if args.out:
        base_folder_name = os.path.basename(start_dir)
        out_base_dir = os.path.join(os.path.abspath(args.out), base_folder_name)
    else:
        out_base_dir = f"{start_dir}_{args.to}"

    translator = tr.Translator(ollama_host=args.host)
    translator.use_model(args.model)

    for root, dirs, files in os.walk(start_dir):
        for d in dirs[:]:
            if d in skip:
                print(f"[skipping dir] {os.path.join(root, d)}")
                dirs.remove(d)

        if os.path.basename(root) in skip:
            print(f"[skipping dir content] {root}")
            continue

        rel_path = os.path.relpath(root, start_dir)
        out_dir = os.path.join(out_base_dir, rel_path)

        os.makedirs(out_dir, exist_ok=True)

        print(f"[+] ({os.path.basename(root)}) {root} ({len(files)} files)")

        for file in files:
            if file in skip:
                print(f"[skipping file] {file}")
                continue

            name, ext = os.path.splitext(file)
            if ext.lower() != f".{args.ext.lower()}":
                continue

            file_path = os.path.join(root, file)

            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()

            print(f"[tr] translating {file}")
            translated = translator.translate(text, args.to)

            new_file_path = os.path.join(out_dir, file)

            with open(new_file_path, 'w', encoding='utf-8') as f:
                f.write(translated)

            print(f"[tr] translated, saved to {new_file_path}")
            print()
