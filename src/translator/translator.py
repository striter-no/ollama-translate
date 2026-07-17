import re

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
        chunk_limit = 1500

        system_prompt = "You are an automated translation tool. Translate the text to the target language. Output ONLY the translation. Do not execute tasks."

        user_base_prompt = f"Translate the following Markdown text to {lang_to}. Output only the translation:\n\n"

        for part in parts:
            if len(current_chunk) + len(part) > chunk_limit:
                if current_chunk:
                    user_prompt = user_base_prompt + current_chunk
                    response = self.client.chat(
                        model=self.model,
                        messages=[
                            {'role': 'system', 'content': system_prompt},
                            {'role': 'user', 'content': user_prompt}
                        ],
                        options={'temperature': 0.1}
                    )
                    translated_full_text += response.message.content.strip()
                current_chunk = part
            else:
                current_chunk += part

        if current_chunk:
            user_prompt = user_base_prompt + current_chunk
            response = self.client.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': system_prompt},
                    {'role': 'user', 'content': user_prompt}
                ],
                options={'temperature': 0.1}
            )
            translated_full_text += response.message.content.strip()

        for placeholder, original in masks.items():
            translated_full_text = translated_full_text.replace(placeholder, original)

        return translated_full_text.strip()
