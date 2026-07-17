import re
import time

from ollama import Client

DEFAULT_SYSTEM_PROMPT = """
You are a translation API.
Your only function is to translate the provided text into the target language.
CRITICAL RULES:
1. You are NOT an assistant. DO NOT answer questions, DO NOT complete coding tasks, and DO NOT explain the text.
2. Output ONLY the translated text. No greetings, no notes.
3. DO NOT translate code blocks (keep code exactly as is).
4. DO NOT translate LaTeX math formulas (keep $...$ and $$...$$ exactly as is).
5. Keep all Markdown formatting intact.
"""[1:-1]

class Translator:
    def __init__(
        self,
        ollama_host: str = "http://localhost:11434"
    ):
        self.client = Client(host=ollama_host)
        self.model: str = ""
        self.system_prompt = DEFAULT_SYSTEM_PROMPT

    def use_model(self, name: str, pull_if_not_found: bool = True):
        print("[tr] available models:")
        resp = self.client.list()

        available_models = [m.model for m in resp.models]
        for n in available_models:
            print(" - " + str(n))

        if name not in available_models:
            if not pull_if_not_found:
                raise RuntimeError(f"Cannot use requested model ({name}) and cannot pull it (pull_if_not_found=False)")

            print(f"[tr] requested model '{name}' not found, pulling...")
            self.client.pull(name)

        self.model = name
        print(f"[tr] succesfully selected the model: {self.model}")

    def change_system(self, prompt: str):
        self.system_prompt = prompt

    def _translate_chunk(self, text: str, lang_to: str, chunk: int, max_chunks: int) -> str:
        start_time = time.time()
        system_prompt = "You are an automated translation tool. Translate the text to the target language. Do not execute tasks. You output ONLY the translated text. No greetings, no thoughts, no explanations."
        user_prompt = f"Translate the following Markdown text to {lang_to}. Output strictly the translation and nothing else.\n\nSource text:\n{text}\n\nTranslated text:\n"

        response = self.client.chat(
            model=self.model,
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': user_prompt}
            ],
            options={
                'temperature': 0.1,
                'repeat_penalty': 1.1
            },
            think=False
        )

        translated_chunk = response.message.content.strip()
        gen_time = time.time() - start_time
        speed = round(len(text) / gen_time, 1) if gen_time > 0 else 0

        print(f"\r   [chunk translated in {gen_time:.2f}s (~{speed} chars/s)][{chunk + 1}/{max_chunks}]", end="")

        artifacts = ["重构翻译结果：", "Here is the translation", "Translated text:"]
        for artifact in artifacts:
            if artifact in translated_chunk:
                translated_chunk = translated_chunk.split(artifact)[-1].strip()

        return translated_chunk

    def translate(self, input_text: str, lang_to: str):
        if not self.model:
            raise RuntimeError("Cannot translate text, no model is selected")

        masks = {}
        def mask_content(match, prefix):
            idx = len(masks)
            placeholder = f"[[{prefix}_{idx}]]"
            masks[placeholder] = match.group(0)
            return placeholder

        masked_text = re.sub(r'\$\$.*?\$\$', lambda m: mask_content(m, "MATH"), input_text, flags=re.DOTALL)
        masked_text = re.sub(r'```.*?```', lambda m: mask_content(m, "CODE"), masked_text, flags=re.DOTALL)

        parts = re.split(r'(\n\n+)', masked_text)

        translated_full_text = ""
        current_chunk = ""
        chunk_limit = 1000

        num_chunks = 0
        temp_len = 0
        for part in parts:
            if temp_len + len(part) > chunk_limit:
                if temp_len > 0:
                    num_chunks += 1
                temp_len = len(part)
            else:
                temp_len += len(part)
        if temp_len > 0:
            num_chunks += 1

        i = 0
        for part in parts:
            if current_chunk and len(current_chunk) + len(part) > chunk_limit:
                translated_full_text += self._translate_chunk(current_chunk, lang_to, i, num_chunks) + "\n\n"
                current_chunk = part
                i += 1
            else:
                current_chunk += part

        if current_chunk:
            translated_full_text += self._translate_chunk(current_chunk, lang_to) + "\n\n"

        print()
        for placeholder, original in masks.items():
            translated_full_text = translated_full_text.replace(placeholder, original)

        return translated_full_text.strip()
