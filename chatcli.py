import argparse
from dotenv import load_dotenv
from app.alba_adapter import AlbaAdapter
from app.rag_adapter import Retriever

def main():
    load_dotenv()
    parser = argparse.ArgumentParser()
    args = parser.parse_args()

    adapter = AlbaAdapter()
    retriever = Retriever(k=3)

    print("Alba (AI Avatar for NYP). Type your message. Ctrl-D to exit.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except EOFError:
            print("\n[Session ended]")
            break

        if not user_input:
            continue

        docs = retriever.build_context(user_input)
        answer = adapter.split_reply(user_input, docs)
        print(f"Alba: {answer}\n")

if __name__ == "__main__":
    main()
