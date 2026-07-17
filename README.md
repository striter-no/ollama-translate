# Ollama Translate

Simple project for translating files and whole directories via local LLMs

In sake of performance, translator exclude code and LaTeX blocks (\`\`\` and $$). LLM will translate text only outside them, and then program will insert those blocks back to the translated text.

Also translator uses chunking for large texts, so for 1 page it can produce multiple API calls

## Usage

Firstly install requirements (only ollama and local module)

```shell
python3 -m venv .venv
source ./.venv/bin/activate

pip install ollama
pip install .
```

And then you can translate files/directories:

```sh
# Example
python ./code/translate_dir.py \
     --dir ./.dev/math_chapters \
     --to RU \
     --host http://localhost:9993 \
     --out ./.dev/translated \
     --model qwen2.5:14b \
     --skip ./.dev/skip.txt

# See help
python ./code/translate_page.py --help
python ./code/translate_dir.py --help
```

Script can automaticly pull model if not presented
