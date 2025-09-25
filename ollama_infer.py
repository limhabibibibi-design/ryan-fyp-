import ollama

class OllamaLLM:
    def __init__(self, model="llama3:8b"):
        self.model = model

    def chat(self, prompt: str) -> str:
        response = ollama.chat(model=self.model, messages=[
            {"role": "user", "content": prompt}
        ])
        return response["message"]["content"]
