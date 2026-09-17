import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from qdrant_client import QdrantClient

load_dotenv()

qdrant = QdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY"))
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

COLLECTION_NAME = "nyayasathi_cases"


def embede_query(query: str):
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=query,
        config=types.EmbedContentConfig(task_type="RETRIEVAL_QUERY"),
    )
    return response.embeddings[0].values


def vector_search(query_vector: list, k: int):
    search_results = qdrant.query_points(
        collection_name=COLLECTION_NAME, query=query_vector, limit=k, with_payload=True
    )
    return search_results


def generate_answer(prompt: str):
    llm_response = client.models.generate_content(
        model="gemini-3.6-flash", contents=prompt
    )
    return llm_response


def generate_prompt(context_text: str, user_query: str):
    prompt = f"""
    You are NyayaSathi, a highly intelligent legal AI assistant.
    Answer the user's question using ONLY the context provided below from a legal document. 
    If the context does not contain the answer, say "I cannot find the answer in the provided document."
    
    CONTEXT FROM LEGAL DOCUMENT:
    {context_text}
    
    USER QUESTION: 
    {user_query}
    
    FINAL ANSWER:
    """
    return prompt


def search_case_law(query: str, k: int = 3):
    query_vector = embede_query(query)
    result = vector_search(query_vector, k)
    context_text = "\n".join([hit.payload.get("text", "") for hit in result.points])
    prompt_text = generate_prompt(context_text, query)
    answer = generate_answer(prompt_text)

    print("\n================ NYAYASATHI'S ANSWER ================\n")
    print(answer.text)
    print("\n=====================================================\n")


if __name__ == "__main__":
    test_query = (
        "What is the supreme court's view on irretrievable breakdown of marriage?"
    )
    search_case_law(test_query)
