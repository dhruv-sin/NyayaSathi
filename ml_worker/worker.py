import os
import json
import redis
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# 1. Connect to Upstash Redis
# decode_responses=True automatically converts Redis byte-strings into standard Python strings
redis_client = redis.Redis.from_url(os.getenv("REDIS_URI"), decode_responses=True)


def start_worker():
    print("🚀 ML Worker booted successfully.")
    print("🎧 Listening on 'nyayasathi-ocr-queue'...")

    while True:
        try:
            # 2. Block and wait for a message.
            # This will pause execution until Node.js pushes a ticket.
            queue_name, message = redis_client.blpop("nyayasathi-ocr-queue")

            # 3. Parse the JSON ticket
            task = json.loads(message)
            document_id = task.get("documentId")
            file_path = task.get("filePath")

            print(f"\n[⚡ TICKET RECEIVED] Document ID: {document_id}")
            print(f"[📂 FILE LOCATED] Path: ../{file_path}")

            # --- NEXT SPRINT: ML PIPELINE WILL GO HERE ---
            # 1. Connect to MongoDB and change status to 'PROCESSING'
            # 2. Run PyMuPDF to extract text
            # 3. Run PaddleOCR for scanned images
            # 4. Save text back to MongoDB and change status to 'COMPLETED'
            # ---------------------------------------------

            print("[✅ MVP BRIDGE TEST SUCCESSFUL]\n")

        except Exception as e:
            print(f"❌ Worker Error: {e}")


if __name__ == "__main__":
    start_worker()
