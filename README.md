# 🔍 Semantic Research Paper Search System

> An AI-powered semantic search engine for research papers — combining vector embeddings, FAISS indexing, and multi-stage retrieval pipelines with an interactive web dashboard.

![Stack](https://img.shields.io/badge/Stack-React_%2B_Flask_%2B_FAISS-blue?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)
![Auth](https://img.shields.io/badge/Auth-JWT-orange?style=flat-square)

---

## 📌 Overview

This system enables researchers and developers to upload PDF papers and run intelligent semantic queries — going far beyond keyword matching. The backend pipeline combines **Query Expansion**, **MMR diversification**, and **Cross-Encoder Reranking** to surface the most relevant, diverse results.

---

## ✨ Features

| Feature                    | Description                                        |
| -------------------------- | -------------------------------------------------- |
| 📄 PDF Upload & Parsing    | Automatic PDF ingestion with semantic chunking     |
| 🧠 Semantic Embeddings     | SentenceTransformer-powered vector representations |
| ⚡ FAISS Vector Search     | Fast approximate nearest-neighbor retrieval        |
| 🔄 Query Expansion         | WordNet synonym expansion for broader recall       |
| 🎯 MMR Reranking           | Maximal Marginal Relevance for result diversity    |
| 🏆 Cross-Encoder Reranking | Deep transformer rescoring for precision           |
| 📊 Dashboard UI            | Stats, library management, and search interface    |
| 🔐 JWT Authentication      | Role-based access control (Admin / User)           |

---

## 🏗️ Architecture

```
User Query
    ↓
React Frontend  (Vite + TailwindCSS)
    ↓
Flask REST API
    ↓
Query Expansion  ──── WordNet synonyms
    ↓
SentenceTransformer Embedding
    ↓
FAISS Vector Search  ──── Approximate nearest neighbors
    ↓
MMR  ──── Diversity filtering
    ↓
Cross-Encoder Reranking  ──── Deep rescoring
    ↓
Results → UI
```

---

## 🛠️ Tech Stack

**Frontend**

- React + Vite
- TailwindCSS
- Chart.js / Recharts

**Backend**

- Flask REST API
- FAISS (Facebook AI Similarity Search)
- Sentence Transformers (`all-MiniLM-L6-v2` or similar)
- SQLite
- JWT Authentication

---

## 📁 Project Structure

```
semantic-search-system/
│
├── backend/
│   ├── api_server.py          # Flask REST API + JWT auth
│   ├── pdf_semantic_search.py # Core search pipeline
│   ├── db.py                  # SQLite database layer
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/             # Route-level pages
│   │   └── services/          # API service layer
│   ├── package.json
│   └── vite.config.js
│
├── pdf_library/               # PDF storage (git-ignored)
├── search_data/               # FAISS index + SQLite DB (git-ignored)
├── .gitignore
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- Node.js 18+

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/semantic-search-system.git
cd semantic-search-system
```

### 2. Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux

# Install dependencies
pip install -r requirements.txt

# Start the server
python api_server.py
```

Backend runs at: `http://localhost:5000`

**Default credentials:**

```
username: admin
password: admin123
```

### 3. Frontend Setup

```bash
cd frontend

npm install
npm run dev
```

Frontend runs at: `http://localhost:5173`

---

## 📡 API Reference

### Public Endpoints

| Method | Endpoint      | Description       |
| ------ | ------------- | ----------------- |
| `GET`  | `/api/health` | Health check      |
| `POST` | `/api/login`  | Authenticate user |

### Authenticated Endpoints

| Method | Endpoint          | Description           |
| ------ | ----------------- | --------------------- |
| `POST` | `/api/search`     | Run semantic search   |
| `POST` | `/api/upload`     | Upload PDF documents  |
| `GET`  | `/api/statistics` | Retrieve system stats |
| `GET`  | `/api/pdfs`       | List PDF library      |

### Admin Endpoints

| Method | Endpoint         | Description         |
| ------ | ---------------- | ------------------- |
| `POST` | `/api/register`  | Register new user   |
| `POST` | `/api/reprocess` | Reprocess documents |
| `POST` | `/api/rebuild`   | Rebuild FAISS index |

---

## 🧠 Search Pipeline — Deep Dive

### Stage 1 — Query Expansion

Expands the user's query with WordNet synonyms to improve recall.

```
Input:  "neural networks"
Output: "neural networks neuronal nervous network net web"
```

### Stage 2 — FAISS Vector Retrieval

The expanded query is embedded and matched against the FAISS index using approximate nearest-neighbor search for fast retrieval at scale.

### Stage 3 — MMR (Maximal Marginal Relevance)

Filters redundant results by balancing **relevance** and **diversity**, ensuring the top-k results cover distinct aspects of the query.

### Stage 4 — Cross-Encoder Reranking

A deep bi-encoder reranker scores each (query, chunk) pair directly, producing the final precision-ranked output.

---

## 💾 Data Storage

```
pdf_library/
├── paper_001.pdf
└── paper_002.pdf

search_data/
├── pdf_search.db       # SQLite: metadata, users, chunks
└── faiss_idmap.index   # Persistent FAISS vector index
```

---

## ☁️ Deployment

| Layer       | Platform                                             |
| ----------- | ---------------------------------------------------- |
| Frontend    | Vercel                                               |
| Backend API | Render                                               |
| Storage     | Local filesystem (see Future Work for cloud upgrade) |

**Recommended Production Architecture:**

```
Vercel  (React SPA)
    ↓
Render  (Flask API + Gunicorn)
    ↓
FAISS + SQLite  (persistent disk)
    ↓
PDF Storage  (local / S3)
```

---

## 🔮 Future Improvements

- [ ] PostgreSQL + pgvector for scalable vector storage
- [ ] Docker Compose for one-command deployment
- [ ] AWS S3 / GCS for PDF storage
- [ ] LLM-based answer generation (RAG)
- [ ] In-UI PDF preview
- [ ] Query analytics dashboard
- [ ] Streaming search results

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 👤 Author

**Sanjith Sampath** — AI / Machine Learning Projects

---

> ⭐ If this project was helpful, consider starring the repo!
