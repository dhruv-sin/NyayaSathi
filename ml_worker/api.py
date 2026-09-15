import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai
from qdrant_client import QdrantClient

load_dotenv()

# Initialize Clients
qdrant = QdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY"))
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
COLLECTION_NAME = "nyayasathi_cases"

# Initialize FastAPI App
app = FastAPI(title="NyayaSathi ML Microservice")

# Define the expected JSON payload
class ChatQuery(BaseModel):
    question: str
    top_k: int = 3

@app.post("/ask")
def ask_case_law(query: ChatQuery):
    try:
        print(f"\n[API GET] New Question Received: {query.question}")
        
        # 1. Embed the Question
        response = genai.embed_content(
            model="models/gemini-embedding-001",
            content=query.question,
            task_type="retrieval_query",
        )
        query_vector = response["embedding"]

        # 2. Vector Search
        search_results = qdrant.query_points(
            collection_name=COLLECTION_NAME,
            query=query_vector,
            limit=query.top_k,
            with_payload=True,
        )

        # 3. Format Context
        context_text = "\n\n".join([hit.payload.get("text", "") for hit in search_results.points])
        
        # 4. Prompt the LLM
        prompt = f"""
        You are NyayaSathi, a highly intelligent legal AI assistant.
        Answer the user's question using ONLY the context provided below from a legal document. 
        If the context does not contain the answer, say "I cannot find the answer in the provided document."
        
        CONTEXT FROM LEGAL DOCUMENT:
        {context_text}
        
        USER QUESTION: 
        {query.question}
        
        FINAL ANSWER:
        """
        
        model = genai.GenerativeModel('gemini-3.6-flash')
        llm_response = model.generate_content(prompt)
        
        # 5. Return JSON to Node.js
        return {
            "status": "success",
            "answer": llm_response.text,
            "sources_used": len(search_results.points)
        }

    except Exception as e:
        print(f"❌ API Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# To run this server, use the command below in the terminal:
# uvicorn api:app --reload --port 8000