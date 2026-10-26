
<div align="center">

# ⚖️ NyayaSathi

### **Distributed Multi-Document Legal AI & Case Law RAG Architecture**

*Decoupling high-throughput Node.js/TypeScript API routing from asynchronous Python ML inference, 768-dim Gemini dense vector retrieval, and session-scoped legal analysis.*

[![TypeScript](https://img.shields.io/badge/TypeScript-7.0-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![Express.js](https://img.shields.io/badge/Express.js-5.2-000000?style=for-the-badge&logo=express&logoColor=white)](https://expressjs.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Python_3.11-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-3.0_Flash-8E75B2?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev/)
[![Qdrant](https://img.shields.io/badge/Qdrant-Vector_DB-DC244C?style=for-the-badge)](https://qdrant.tech/)
[![Redis](https://img.shields.io/badge/Upstash_Redis-ioredis-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://upstash.com/)
[![MongoDB](https://img.shields.io/badge/MongoDB-Mongoose-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://www.mongodb.com/)

[🏗️ Architecture](#️-system-architecture) •
[🚀 Tech Stack](#-tech-stack--dependencies) •
[✨ Features](#-key-features) •
[📁 Structure](#-project-structure) •
[🛠️ Getting Started](#️-getting-started) •
[🔌 API Workflow](#-core-api-workflow)

</div>

---

> **NyayaSathi** is a multi-document legal AI microservice architecture decoupling a TypeScript and Express.js API Gateway from a Python FastAPI inference worker using Upstash Redis message queues, MongoDB, Qdrant vector schemas, and Google Gemini dense embeddings.

---

## 🏗️ System Architecture

NyayaSathi separates user-facing API management, file uploads, and session persistence from compute-heavy machine learning and vector retrieval operations:

```text
                        ┌────────────────────────┐
                        │      Client / UI       │
                        └───────────┬────────────┘
                                    │ HTTP / REST (PDF Upload & Chat)
                                    ▼
                        ┌────────────────────────┐
                        │  TypeScript & Express  │
                        │      API Gateway       │
                        │       (src/app.ts)     │
                        └──┬────────┬─────────┬──┘
                           │        │         │
          ┌────────────────┘        │         └────────────────┐
          │ Mongoose                │ ioredis (Async Queue)    │ Axios (HTTP POST /ask)
          ▼                         ▼                          ▼
┌───────────────────┐     ┌───────────────────┐      ┌────────────────────┐
│   MongoDB Atlas   │     │   Upstash Redis   │      │   Python FastAPI   │
│ (Session & Docs)  │     │  (Message Broker) │      │     ML Worker      │
└───────────────────┘     └─────────┬─────────┘      │ (ml_worker/api.py) │
                                    │                └─────────┬──────────┘
                                    │ Job Consumer             │
                                    ▼                          │
                          ┌───────────────────┐                │
                          │ Background Worker │                │
                          │(ml_worker/worker) │                │
                          └─────────┬─────────┘                │
                                    │                          │
                                    └────────────┬─────────────┘
                                                 │
                                    ┌────────────┴────────────┐
                                    ▼                         ▼
                           ┌─────────────────┐       ┌─────────────────┐
                           │  Qdrant Vector  │       │  Google GenAI   │
                           │    Database     │       │   Gemini SDK    │
                           └─────────────────┘       └─────────────────┘

```

---

## 🚀 Tech Stack & Dependencies

### 1. API Gateway (Root — Node.js & TypeScript)

* **Runtime & Framework:** Node.js (ES Modules), Express.js (`^5.2.1`), TypeScript (`^7.0.2`)
* **Database & ODM:** MongoDB Atlas, Mongoose (`^9.9.5`)
* **Message Queue & Caching:** Upstash Redis via `ioredis` (`^6.0.0`)
* **File Handling:** `multer` (`^2.3.0`) for temporary PDF storage (`public/temp`)
* **Inter-Service Communication:** `axios` (`^1.20.0`), `dotenv` (`^17.4.2`)
* **Development Tooling:** `tsx` (`^4.23.13` watch mode), `prettier` (`^3.9.6`)

### 2. ML Inference & Worker Service (`ml_worker/` — Python 3.11)

* **API Framework:** FastAPI, Uvicorn, Pydantic (`BaseModel`)
* **AI & Embeddings:** Google GenAI SDK (`gemini-embedding-001` at 768 dimensions & `gemini-3.0-flash`)
* **Vector Search:** Qdrant Vector Database
* **Utilities & Formatting:** `python-dotenv`, `pymongo` / `bson`, `dnspython`, `black`

---

## ✨ Key Features

* **Decoupled Ingestion Pipeline:** Uploaded legal PDFs are buffered via `multer` into `public/temp`, registered in MongoDB, and pushed to an Upstash Redis queue via `ioredis` so `ml_worker/worker.py` can chunk and embed documents asynchronously without blocking the main event loop.
* **768-Dim Dense Vector Retrieval:** Queries sent to `/ask` are embedded on the fly using `gemini-embedding-001` (768 dimensions) and matched against session-scoped legal documents in Qdrant.
* **Case Law RAG Generation:** Synthesizes retrieved legal context using `gemini-3.0-flash` to answer complex questions regarding case facts, involved parties, and court decisions.
* **Strict Type Safety:** Enforces modern TypeScript configuration across controllers, middlewares, models, routes, and services alongside Pydantic schema validation in Python.

---

## 📁 Project Structure

```text
NyayaSathi/
├── ml_worker/                  # Python 3.11 ML & Vector Service
│   ├── venv/                   # Python virtual environment
│   ├── .env                    # Python service environment variables
│   ├── api.py                  # FastAPI server (POST /ask for case law RAG)
│   ├── worker.py               # Redis queue consumer for PDF ingestion & embedding
│   └── test_retrieval.py       # Vector retrieval & embedding test suite
│
├── public/
│   └── temp/                   # Temporary staging directory for Multer PDF uploads
│
├── src/                        # TypeScript Express API Gateway
│   ├── config/                 # Database, Redis, and environment configurations
│   ├── controllers/            # Route handlers (e.g., chat.controller.ts)
│   ├── middlewares/            # Multer upload, auth, and error handling middlewares
│   ├── models/                 # Mongoose schemas for sessions, users, and documents
│   ├── routes/                 # Express REST API route definitions
│   ├── services/               # Business logic, queue producers, & FastAPI bridges
│   ├── utils/                  # Helper functions, async wrappers, & API responses
│   ├── app.ts                  # Express app initialization & middleware binding
│   └── server.ts               # Gateway entry point & DB/Redis connection bootstrap
│
├── .env                        # Node.js gateway environment variables
├── .gitignore
├── .prettierignore
├── .prettierrc                 # Prettier code formatting rules
├── package.json                # Node dependencies & scripts (tsx, tsc, prettier)
└── tsconfig.json               # TypeScript compiler configuration

```

---

## 🛠️ Getting Started

### Prerequisites

* **Node.js** (v18+ / v20+ recommended)
* **Python** (`3.11`)
* **MongoDB Atlas** URI (or local MongoDB instance)
* **Upstash Redis** URI (or local Redis instance)
* **Qdrant** instance (Cloud or Local)
* **Google Gemini API Key**

---

### 1. Clone the Repository

```bash
git clone [https://github.com/dhruv-sin/NyayaSathi.git](https://github.com/dhruv-sin/NyayaSathi.git)
cd NyayaSathi

```

---

### 2. Configure Environment Variables

Create `.env` files in both the project root and the `ml_worker/` directory:

**Root `.env` (Express API Gateway)**

```env
PORT=5000
MONGODB_URI=mongodb+srv://<username>:<password>@cluster.mongodb.net/nyayasathi
REDIS_URL=rediss://default:<password>@<endpoint>.upstash.io:6379
ML_WORKER_URL=[http://127.0.0.1:8000](http://127.0.0.1:8000)

```

**`ml_worker/.env` (Python FastAPI & Worker)**

```env
GEMINI_API_KEY=your_google_gemini_api_key
REDIS_URL=rediss://default:<password>@<endpoint>.upstash.io:6379
QDRANT_URL=https://your-qdrant-cluster-url:6333
QDRANT_API_KEY=your_qdrant_api_key
EMBEDDING_MODEL=gemini-embedding-001
GENERATION_MODEL=gemini-3.0-flash
VECTOR_SIZE=768

```

---

### 3. Install & Run the API Gateway (Node.js / TypeScript)

```bash
# Install dependencies
npm install

# Start the development server with tsx watch
npm run dev

# Format TypeScript files with Prettier
npm run format

# Build for production
npm run build
npm start

```

---

### 4. Install & Run the ML Worker Service (Python 3.11)

Open a new terminal session and navigate to `ml_worker`:

```bash
cd ml_worker

# Create and activate virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install Python packages
pip install fastapi uvicorn pydantic google-genai qdrant-client redis python-dotenv pymongo black

# Terminal 1: Start the FastAPI inference server (Port 8000)
uvicorn api:app --reload --port 8000

# Terminal 2: Start the background Redis document ingestion worker
python worker.py

```

---

## 🔌 Core API Workflow

### 1. Query Case Law (`POST /ask` on ML Worker)

Dispatched by `chat.controller.ts` to the FastAPI service (`http://127.0.0.1:8000/ask`):

**Request Payload (`ChatQuery`):**

```json
{
  "documents": ["doc_id_1", "doc_id_2"],
  "question": "What are the main facts, parties involved, and the Supreme Court's decision in this Transfer Petition?",
  "sessionId": "session_abc123"
}

```

**Execution Pipeline:**

1. Embeds `question` into a 768-dimensional vector using `gemini-embedding-001`.
2. Queries Qdrant filtered by `sessionId` and target `documents`.
3. Feeds top-k legal chunks into `gemini-3.0-flash` to generate a grounded legal response.

---

## 📜 Available NPM Scripts

| Script | Command | Description |
| --- | --- | --- |
| **`npm run dev`** | `tsx watch src/server.ts` | Runs the TypeScript server in watch mode with hot-reloading |
| **`npm run build`** | `tsc` | Compiles TypeScript source code into `dist/` |
| **`npm start`** | `node dist/server.ts` | Runs the compiled production server |
| **`npm run format`** | `prettier --write "src/**/*.ts"` | Formats all TypeScript files in `src/` |

---

