import os
import json
import redis
import uuid
from dotenv import load_dotenv
from pymongo import MongoClient
from bson.objectid import ObjectId
from pathlib import Path
import fitz
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter
import google.generativeai as genai
from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
import time

load_dotenv()
monggo_client = MongoClient(os.getenv("MONGODB_URI"))
db = monggo_client[os.getenv("DB_NAME")]
doc_coll = db["documents"]

redis_client = redis.Redis.from_url(os.getenv("REDIS_URI"), decode_responses=True)
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Qdrant & Gemini Setup
qdrant = QdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY"))
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
COLLECTION_NAME = "nyayasathi_cases"
VECTOR_SIZE = 3072  # Updated to match gemini-embedding-001

# Self-Healing Qdrant Initialization
if not qdrant.collection_exists(COLLECTION_NAME):
    qdrant.create_collection(
        collection_name=COLLECTION_NAME,
        vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
    )
else:
    # If the collection exists but has the old 768 size, rebuild it.
    collection_info = qdrant.get_collection(COLLECTION_NAME)
    if collection_info.config.params.vectors.size != VECTOR_SIZE:
        print(f"⚠️ Rebuilding Qdrant collection to match {VECTOR_SIZE} dimensions...")
        qdrant.delete_collection(COLLECTION_NAME)
        qdrant.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
        )


def chunk_text(text, chunk_size=1000, overlap=200):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        length_function=len,
        separators=["\n\n", "\n", " ", ""],
    )
    chunks = text_splitter.split_text(text)
    return chunks


def start_worker():
    print("🚀 ML Worker booted successfully.")
    print("🎧 Listening on 'nyayasathi-ocr-queue'...")

    while True:
        try:
            queue_name, message = redis_client.blpop("nyayasathi-ocr-queue")

            task = json.loads(message)
            document_id = task.get("documentId")
            file_path = task.get(f"filePath")

            print(f"\n[⚡ TICKET RECEIVED] Document ID: {document_id}")
            absolute_target = PROJECT_ROOT / file_path

            doc_coll.update_one(
                {"_id": ObjectId(document_id)}, {"$set": {"status": "PROCESSING"}}
            )

            doc = fitz.open(absolute_target)
            full_text = chr(12).join([page.get_text() for page in doc])

            print("Chunking text...")
            text_chunks = chunk_text(full_text)
            print(f"Created {len(text_chunks)} chunks.")

            if not text_chunks:
                print("⚠️ No text extracted. Skipping embeddings.")
                doc_coll.update_one(
                    {"_id": ObjectId(document_id)},
                    {
                        "$set": {
                            "status": "COMPLETED",
                            "extractedText": "",
                            "chunks": [],
                        }
                    },
                )
                continue

            # ... (previous code) ...
            print("Generating Embeddings in Batches & Storing in Qdrant...")
            points = []
            BATCH_SIZE = 50

            for i in range(0, len(text_chunks), BATCH_SIZE):
                batch_chunks = text_chunks[i : i + BATCH_SIZE]

                # Send 50 chunks to Gemini at the exact same time
                response = genai.embed_content(
                    model="models/gemini-embedding-001",
                    content=batch_chunks,
                    task_type="retrieval_document",
                )

                embeddings = response["embedding"]

                # Bundle the returned vectors into Qdrant Points
                for j, (chunk, vector) in enumerate(zip(batch_chunks, embeddings)):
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

                # THE THROTTLE: Check if there are still more chunks left to process
                if i + BATCH_SIZE < len(text_chunks):
                    print("⏳ Google API Limit reached. Pausing for 60 seconds...")
                    time.sleep(60)

            # Upsert all points to the Vector DB at once
            qdrant.upsert(collection_name=COLLECTION_NAME, points=points)
            print(f"✅ Indexed {len(points)} vectors in Qdrant.")
            doc_coll.update_one(
                {"_id": ObjectId(document_id)},
                {
                    "$set": {
                        "status": "COMPLETED",
                        "extractedText": full_text,
                        "chunks": text_chunks,
                    }
                },
            )
            print("[✅ MVP BRIDGE TEST SUCCESSFUL]\n")

        except Exception as e:
            print(f"❌ Worker Error: {e}")


if __name__ == "__main__":
    start_worker()
