# pip install -q -U google-genai to use Gemini as a client

import os
import numpy as np
from google import genai
from google.genai import types
from lightrag.utils import EmbeddingFunc
from lightrag import LightRAG, QueryParam
from sentence_transformers import SentenceTransformer
from lightrag.kg.shared_storage import initialize_pipeline_status
import asyncio
import nest_asyncio

# Apply nest_asyncio to solve event loop issues
nest_asyncio.apply()
gemini_api_key = "AIzaSyCvm-UBpJY8nQJpFCSRLfmTgKs8EMhYBww"
model = SentenceTransformer("all-MiniLM-L6-v2")
client = genai.Client(api_key=gemini_api_key)

WORKING_DIR = "dickens"
if not os.path.exists(WORKING_DIR):
    os.mkdir(WORKING_DIR)

# ✨ LLM function using Gemini
async def llm_model_func(
    prompt, system_prompt=None, history_messages=[], keyword_extraction=False, **kwargs
) -> str:
    
    if history_messages is None:
        history_messages = []

    combined_prompt = ""
    if system_prompt:
        combined_prompt += f"{system_prompt}\n"

    for msg in history_messages:
        combined_prompt += f"{msg['role']}: {msg['content']}\n"

    combined_prompt += f"user: {prompt}"

    response = client.models.generate_content(
        model="gemini-1.5-flash",
        contents=[combined_prompt],
        config=types.GenerateContentConfig(max_output_tokens=500, temperature=0.1),
                
    )
    return response.text



# 🔢 Embedding function
async def embedding_func(texts: list[str]) -> np.ndarray:
    #model = SentenceTransformer("all-MiniLM-L6-v2")
    embeddings = model.encode(texts, convert_to_numpy=True)
    return embeddings


# 🧠 Initialize LightRAG
async def initialize_rag():
    rag = LightRAG(
        working_dir=WORKING_DIR,
        llm_model_func=llm_model_func,
        max_parallel_insert = 4,
        embedding_func=EmbeddingFunc(
            embedding_dim=384,
            max_token_size=8192,
            func=embedding_func,
        ),
    )
    await rag.aclear_cache()
    await rag.initialize_storages()
    await initialize_pipeline_status()

    return rag


# # 🔁 Main loop for interactive query
# def main():
#     # Initialize RAG
#     rag = asyncio.run(initialize_rag())

#     print("\n✅ RAG is ready. Type your questions below.")
#     print("❌ Type 'Q' or 'Quit' to exit.\n")

#     while True:
#         query = input("Your query: ").strip()
#         if query.lower() in ["q", "quit"]:
#             print("👋 Exiting RAG chatbot. Goodbye!")
#             break
#         # param=QueryParam(mode="mix", top_k=5, response_type="single line")
#         # print(param)
#         response = rag.query(
#             query=query,
#             param=QueryParam(mode="mix", top_k=5, response_type="single line",stream=True,only_need_context=True),
#         )

#         print(f"🤖 Response: {response}\n")


# # ▶ Entry point
# if __name__ == "__main__":
#     main()
