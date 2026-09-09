import os
import json
import redis
from dotenv import load_dotenv
from pymongo import MongoClient
from bson.objectid import ObjectId
from pathlib import Path
import fitz  # Standard PyMuPDF import


load_dotenv()
monggo_client = MongoClient(os.getenv("MONGODB_URI"))
db = monggo_client[os.getenv("DB_NAME")]
doc_coll = db["documents"]

redis_client = redis.Redis.from_url(os.getenv("REDIS_URI"), decode_responses=True)
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def start_worker():
    print("🚀 ML Worker booted successfully.")
    print("🎧 Listening on 'nyayasathi-ocr-queue'...")

    while True:
        try:
            queue_name, message = redis_client.blpop("nyayasathi-ocr-queue")

            # 3. Parse the JSON ticket
            task = json.loads(message)
            document_id = task.get("documentId")
            file_path = task.get(f"filePath")

            print(f"\n[⚡ TICKET RECEIVED] Document ID: {document_id}")
            print(f"[📂 FILE LOCATED] Path: ../{file_path}")
            # --- NEXT SPRINT: ML PIPELINE WILL GO HERE ---
            # 1. Connect to MongoDB and change status to 'PROCESSING'
            # 2. Run PyMuPDF to extract text
            # 3. Run PaddleOCR for scanned images
            # 4. Save text back to MongoDB and change status to 'COMPLETED'
            # ---------------------------------------------
            absolute_target=PROJECT_ROOT/file_path
            print('CHANGING STATUS')
            doc_coll.update_one(
                {"_id": ObjectId(document_id)}, {"$set": {"status": "PROCESSING"}}
            )
            print('activating fitz')
            doc=fitz.open(absolute_target)
            full_text=chr(12).join([page.get_text() for page in doc])
            doc_coll.update_one({"_id":ObjectId(document_id)},{"$set":{"status":"completed","extractedText":full_text}})
            print("[✅ MVP BRIDGE TEST SUCCESSFUL]\n")

        except Exception as e:
            print(f"❌ Worker Error: {e}")


if __name__ == "__main__":
    start_worker()
