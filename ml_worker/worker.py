import os  # for env
import json  # to convert string from reddis into dictonary
import time  # to delay 60 sec
import uuid  # to generate point id
from pathlib import Path  # to get access to the root directory
from dotenv import load_dotenv  # to load environment variable
import fitz  # to read pdf
import redis  # to connect to node backend
from pymongo import MongoClient  # to connect to mongoDB
from bson.objectid import ObjectId  # to set mongoDB object id
from google import genai#for LLM
from google.genai import types
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
)  # for chuking using tokens
from qdrant_client import QdrantClient  # to connect to qdrant vector database
from qdrant_client.models import (
    VectorParams,
    Distance,
    PointStruct,
)  # for setup of qdrant data stream

load_dotenv()

# --- DATABASE & CLIENT SETUP ---
mongo_client = MongoClient(os.getenv("MONGODB_URI"))
db = mongo_client[os.getenv("DB_NAME")]
doc_coll = db["documents"]

# reddis connection
redis_client = redis.Redis.from_url(os.getenv("REDIS_URI"), decode_responses=True)

# initialising qdrant
qdrant = QdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY"))
COLLECTION_NAME = "nyayasathi_cases"
VECTOR_SIZE = 3072

# reconfigure Qdrant collection
if not qdrant.collection_exists(COLLECTION_NAME):
    qdrant.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )
else:
    collection_size = qdrant.get_collection(COLLECTION_NAME).config.params.vectors.size
    if collection_size != VECTOR_SIZE:
        print("⚠️ Rebuilding Qdrant collection to match vector dimensions...")
        qdrant.delete_collection(COLLECTION_NAME)
        qdrant.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )

# LLM connection
client=genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
PROJECT_ROOT = Path(__file__).resolve().parent.parent


# --- EXTRACTION & CHUNKING ---
def extract_text(file_path: str) -> str:
    with fitz.open(file_path) as doc:
        full_text = chr(12).join([page.get_text() for page in doc])
    return full_text.strip()


def chunk_text(text: str, chunk_size: int = 250, overlap: int = 50) -> list:
    # Use from_tiktoken_encoder constructor to accurately split on tokens
    text_splitter = RecursiveCharacterTextSplitter.from_tiktoken_encoder(
        encoding_name="cl100k_base",
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        separators=["\n\n", "\n", " ", ""],
    )
    chunks = text_splitter.split_text(text)
    print(f"✂️ Created {len(chunks)} chunks.")
    return chunks


# --- EMBEDDING GENERATION ---
def generate_embeddings(chunks: list, document_id: str) -> list:
    points = []
    BATCH_SIZE = 50

    for i in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[i : i + BATCH_SIZE]

        response = client.models.embed_content(
            model="gemini-embedding-001",
            contents=batch,
            config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
        )
        embeddings = [emb.values for emb in response.embeddings]

        for j, (chunk, vector) in enumerate(zip(batch, embeddings)):
            global_index = i + j
            points.append(
                PointStruct(
                    id=str(uuid.uuid4()),
                    vector=vector,
                    payload={
                        "documentId": document_id,
                        "text": chunk,
                        "chunk_index": global_index,
                    },
                )
            )

        if i + BATCH_SIZE < len(chunks):
            print("⏳ Throttling: Pausing for 60 seconds to respect API limits...")
            time.sleep(60)

    return points


# --- WORKER LOOP ---
def start_worker():
    print("🚀 ML Worker booted successfully.")
    print("🎧 Listening on 'nyayasathi-ocr-queue'...")
    while True:
        document_id = None
        try:
            queue_name, message = redis_client.blpop("nyayasathi-ocr-queue")
            task = json.loads(message)
            document_id = task.get("documentId")
            file_path = task.get("filePath")

            print(f"\n[⚡ TICKET RECEIVED] Document ID: {document_id}")

            doc_coll.update_one(
                {"_id": ObjectId(document_id)}, {"$set": {"status": "EXTRACTING_TEXT"}}
            )

            absolute_target = PROJECT_ROOT / file_path
            full_text = extract_text(str(absolute_target))
            print(f"📄 Total {len(full_text)} characters extracted.")

            if not full_text:
                print("⚠️ Extraction returned empty text.")
                doc_coll.update_one(
                    {"_id": ObjectId(document_id)},
                    {"$set": {"status": "FAILED", "error": "No text found in PDF"}},
                )
                continue

            # REDUNDANCY FIX: Just update the status, wait to upload text until the end
            doc_coll.update_one(
                {"_id": ObjectId(document_id)},
                {"$set": {"status": "CHUNKING"}},
            )

            chunks = chunk_text(full_text)
            if not chunks:
                print("⚠️ Chunking produced 0 segments.")
                doc_coll.update_one(
                    {"_id": ObjectId(document_id)},
                    {"$set": {"status": "FAILED", "error": "Failed to chunk document"}},
                )
                continue

            # TYPO & REDUNDANCY FIX: Spelled correctly, no chunks uploaded yet
            doc_coll.update_one(
                {"_id": ObjectId(document_id)}, {"$set": {"status": "EMBEDDING"}}
            )

            points = generate_embeddings(chunks, document_id)

            print(f"💾 Upserting {len(points)} vectors to Qdrant...")
            qdrant.upsert(collection_name=COLLECTION_NAME, points=points)

            # FINAL STEP: Upload all the heavy text payloads at once
            doc_coll.update_one(
                {"_id": ObjectId(document_id)},
                {
                    "$set": {
                        "status": "COMPLETED",
                        "extractedText": full_text,
                        "chunks": chunks,
                    }
                },
            )
            print(f"✅ Document {document_id} fully indexed.\n")

        except Exception as e:
            print(f"❌ Worker Error: {e}")
            if document_id:
                try:
                    doc_coll.update_one(
                        {"_id": ObjectId(document_id)},
                        {"$set": {"status": "FAILED", "error": str(e)}},
                    )
                except Exception as db_e:
                    print(f"❌ Failed to update MongoDB with error state: {db_e}")


if __name__ == "__main__":
    start_worker()
