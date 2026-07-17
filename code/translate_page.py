import argparse
import translator as tr

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--page", type=str, help="Path to the page to translate", required=True)
    parser.add_argument("--to", type=str, help="Language of the translated page", required=True)
    parser.add_argument("--model", type=str, help="Ollama model to use for translations", default="qwen2.5:7b")
    parser.add_argument("--host", type=str, help="Address for ollama server", default="http://localhost:11434")

    args = parser.parse_args()
    path = str(args.page)

    translator = tr.Translator(
        ollama_host=args.host
    )
    translator.use_model(args.model)

    with open(path) as f:
        text = f.read()

    translated = translator.translate(text, args.to)

    parts = path.rsplit(".", 1)
    parts.insert(1, "to_ru")

    with open(".".join(parts), "w") as f:
        f.write(translated)
