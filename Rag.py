from SmartSearch import SearchEngine
from Google_API import generate_streaming_response
from fastapi import FastAPI
from typing import List, Optional
from typing import List, Dict
from pydantic import BaseModel
from starlette.responses import StreamingResponse
import asyncio
import re
from crawl4ai import *
from PromptX import prompt_template
from Scrapy import html_to_markdown
from fastapi.middleware.cors import CORSMiddleware
from lightrag.utils import EmbeddingFunc #pip install lightrag-hku==1.3.6
from lightrag import LightRAG, QueryParam
from lightrag.kg.shared_storage import initialize_pipeline_status
import asyncio
import nest_asyncio
import os
from Graph_context import initialize_rag
import asyncio
from lightrag import LightRAG, QueryParam
# Initialize FastAPI app


app = FastAPI()
rag = asyncio.run(initialize_rag())
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

engine = SearchEngine(excel_path=r"C:\Users\ayadav3\Desktop\React\New_Light_RAG\Confluence\links.xlsx", index_dir=r"C:\Users\ayadav3\Desktop\React\New_Light_RAG\Confluence\indexdir")
knowledge=QueryParam(mode="mix", top_k=4, response_type="Multiple Paragraphs",stream=True,history_turns=4,only_need_prompt=False,only_need_context=True)
 

class ChatRequest(BaseModel):
    prompt : str
    history: List[Dict[str, str]] 

WORKING_DIR = "dickens"
if not os.path.exists(WORKING_DIR):
    os.mkdir(WORKING_DIR)

def clean_html(text):
    text = re.sub(r"^```html\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"\s*```$", "", text, flags=re.MULTILINE)
    return text


def generate_response(prompt: str,history: List[Dict[str, str]]):
    Query=prompt
    results = engine.search(Query)
    #print("results",Query,results)
    if len(results)>0:
       url= results[0]['link']
       print(url)
       data=html_to_markdown(url)
    else:
        data="No context found"   
    knowledge_base= rag.query(query=Query,param=QueryParam(mode="mix", top_k=5, response_type="single line",stream=True,only_need_context=True))
    final_prompt=prompt_template(history,data,knowledge_base,Query,results)
    print(final_prompt)
    new_data=generate_streaming_response(final_prompt)
    new_text= "".join(new_data)
    return new_text


# FastAPI route for streaming LLM responses
@app.post("/chat")
async def stream_llm_response(request: ChatRequest):
    print(request.history)
    return StreamingResponse(generate_response(request.prompt,request.history), media_type="text/plain")