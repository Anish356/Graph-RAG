from Graph_context import initialize_rag
import asyncio
from lightrag import LightRAG, QueryParam
# 🔁 Main loop for interactive query
def main():
    # Initialize RAG
    rag = asyncio.run(initialize_rag())

    print("\n✅ RAG is ready. Type your questions below.")
    print("❌ Type 'Q' or 'Quit' to exit.\n")

    while True:
        query = input("Your query: ").strip()
        if query.lower() in ["q", "quit"]:
            print("👋 Exiting RAG chatbot. Goodbye!")
            break
        # param=QueryParam(mode="mix", top_k=5, response_type="single line")
        # print(param)
        response = rag.query(
            query=query,
            param=QueryParam(mode="mix", top_k=5, response_type="single line",stream=True,only_need_context=True),
        )

        print(f"🤖 Response: {response}\n")


# ▶ Entry point
if __name__ == "__main__":
    main()