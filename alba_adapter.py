from app.ollama_infer import OllamaLLM
from app.rag_adapter import Retriever

class AlbaAdapter:
    def __init__(self):
        self.llm = OllamaLLM()
        self.retriever = Retriever(k=3)

    def reply(self, query: str) -> str:
        # Try retrieving context from RAG
        context = self.retriever.build_context(query)

        if context:
            prompt = f"""You are Alba, a friendly AI avatar for NYP.
Always ground your answers in the context below.
If the context does not contain enough information, say politely
that you cannot provide an answer.

Context:
{context}

User: {query}
Alba:"""
        else:
            # fallback to casual chit-chat
            prompt = f"You are Alba, a friendly AI avatar. Respond casually.\nUser: {query}\nAlba:"

        return self.llm.chat(prompt)
