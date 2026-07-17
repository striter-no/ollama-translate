# Ollama Translate

Simple project for translating files and whole directories via local LLMs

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
