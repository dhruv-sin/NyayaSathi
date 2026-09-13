import os
import json
import redis
from dotenv import load_dotenv
from pymongo import MongoClient
from bson.objectid import ObjectId
from pathlib import Path
import fitz
import re


load_dotenv()
monggo_client = MongoClient(os.getenv("MONGODB_URI"))
db = monggo_client[os.getenv("DB_NAME")]
doc_coll = db["documents"]

redis_client = redis.Redis.from_url(os.getenv("REDIS_URI"), decode_responses=True)
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def chunk_text(text, chunk_size=1000, overlap=200):
    sentences = re.split(r"(?<=\.)\s+", text.strip())
    chunks = []
    current_chunk = []
    current_length = 0
    for sentence in sentences:
        sentence_len = len(sentence)
        if sentence_len + current_length > chunk_size and current_chunk:
            chunks.append(" ".join(current_chunk))
            while current_length > overlap and len(current_chunk) > 1:
                removed_len = current_chunk.pop(0)
                current_length -= len(removed_len) + 1
        current_chunk.append(sentence)
        current_length += len(sentence) + 1
    if current_chunk:
        chunks.append(" ".join(current_chunk))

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
            print(f"[📂 FILE LOCATED] Path: ../{file_path}")
            absolute_target = PROJECT_ROOT / file_path
            print("CHANGING STATUS")
            doc_coll.update_one(
                {"_id": ObjectId(document_id)}, {"$set": {"status": "PROCESSING"}}
            )
            print("activating fitz")
            doc = fitz.open(absolute_target)
            full_text = chr(12).join([page.get_text() for page in doc])
            print("chunking....")
            text_chunk = chunk_text(full_text)
            print(f"created {len(text_chunk)} chunks")
            doc_coll.update_one(
                {"_id": ObjectId(document_id)},
                {
                    "$set": {
                        "status": "completed",
                        "extractedText": full_text,
                        "chunks": text_chunk,
                    }
                },
            )
            print("[✅ MVP BRIDGE TEST SUCCESSFUL]\n")

        except Exception as e:
            print(f"❌ Worker Error: {e}")


if __name__ == "__main__":
    start_worker()
