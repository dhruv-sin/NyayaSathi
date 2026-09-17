import os
from dotenv import load_dotenv
import google.generativeai as genai
from qdrant_client import QdrantClient

load_dotenv()

qdrant = QdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY"))
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

COLLECTION_NAME = "nyayasathi_cases"


def search_case_law(query_text: str, top_k: int = 3):
    print(f"searching for: {query_text}")
    print("converting the query into enbedings")
    response = genai.embed_content(
        model="models/gemini-embedding-001",
        content=query_text,
        task_type="retrieval_query",
    )
    query_vector = response["embedding"]

    print("searching for reference in DB")
    search_results = qdrant.query_points(
        collection_name=COLLECTION_NAME,
        query=query_vector,
        limit=top_k,  # How many chunks to return
        with_payload=True,  # Crucial: We need the actual text back!
    )

    print(f"\n✅ Found {len(search_results.points)} relevant chunks:\n")
    for index, hit in enumerate(search_results.points, 1):
        # 'hit.score' is the math (cosine similarity score: 1.0 is a perfect match)
        print(f"--- MATCH {index} (Score: {hit.score:.4f}) ---")

        # 'hit.payload' contains the dictionary we uploaded earlier
        text = hit.payload.get("text", "")
        doc_id = hit.payload.get("documentId", "")

        print(f"Doc ID: {doc_id}")
        print(f"Text Snippet: {text[:300]}...\n")
    # --- NEW CODE: THE GENERATION PHASE ---
    print("\n🧠 Synthesizing final answer with Gemini LLM...")

    # 1. Combine all the retrieved chunks into one large text block
    context_text = "\n\n".join(
        [hit.payload.get("text", "") for hit in search_results.points]
    )

    # 2. Build the strict prompt
    prompt = f"""
    You are NyayaSathi, a highly intelligent legal AI assistant.
    Answer the user's question using ONLY the context provided below from a legal document. 
    If the context does not contain the answer, say "I cannot find the answer in the provided document."
    
    CONTEXT FROM LEGAL DOCUMENT:
    {context_text}
    
    USER QUESTION: 
    {query_text}
    
    FINAL ANSWER:
    """

    # 3. Ask the LLM to generate the answer using the exact model the API requested
    model = genai.GenerativeModel("gemini-3.6-flash")
    llm_response = model.generate_content(prompt)

    print("\n================ NYAYASATHI'S ANSWER ================\n")
    print(llm_response.text)
    print("\n=====================================================\n")


if __name__ == "__main__":
    # Test Query: Feel free to change this to something specific from your PDF!
    test_query = (
        "What is the supreme court's view on irretrievable breakdown of marriage?"
    )
    search_case_law(test_query)
