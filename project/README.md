# 🤖 AI Document Q&A Backend

A production-ready REST API that lets users upload documents and ask natural language questions — powered by **FastAPI**, **LangChain**, **OpenAI**, **PostgreSQL**, and **Redis**.

Built as a portfolio project demonstrating backend engineering, AI integration, and cloud-ready architecture.

---

## 🧱 Tech Stack

| Layer | Technology |
|-------|-----------|
| Framework | FastAPI (Python) |
| AI / RAG | LangChain + OpenAI API |
| Database | PostgreSQL + pgvector |
| Cache | Redis |
| Storage | AWS S3 |
| Infra | AWS EC2 + RDS |
| CI/CD | GitHub Actions |
| Containerization | Docker + Docker Compose |

---

## 🚀 Features

- 📄 Upload PDFs → auto-chunked and embedded via OpenAI
- 🔍 Ask questions → RAG pipeline retrieves relevant chunks and generates answers
- ⚡ Redis caching for repeated queries (low latency)
- 🔐 API key auth middleware
- 📦 Fully Dockerized, 12-factor-app compliant
- 🧪 Unit tests with pytest

---

## 📁 Project Structure

```
app/
├── main.py              # FastAPI app entry point
├── core/
│   ├── config.py        # Settings via pydantic-settings
│   └── auth.py          # API key middleware
├── api/
│   ├── upload.py        # Document upload endpoint
│   └── query.py         # Q&A endpoint
├── services/
│   ├── embedder.py      # Chunk + embed documents
│   ├── rag.py           # LangChain RAG pipeline
│   ├── cache.py         # Redis cache layer
│   └── storage.py       # S3 upload/download
├── models/
│   └── db.py            # SQLAlchemy models
tests/
├── test_upload.py
└── test_query.py
docker-compose.yml
Dockerfile
requirements.txt
.env.example
```

---

## ⚙️ Local Setup

### 1. Clone & configure
```bash
git clone https://github.com/mono-xyxy/tailored-ai-project-demonstration-github-repo.git
cd tailored-ai-project-demonstration-github-repo
cp .env.example .env
# Fill in your OPENAI_API_KEY and DB credentials in .env
```

### 2. Run with Docker
```bash
docker-compose up --build
```

### 3. API is live at `http://localhost:8000`
- Swagger docs: `http://localhost:8000/docs`

---

## 🔑 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/upload` | Upload a PDF document |
| POST | `/query` | Ask a question about uploaded docs |
| GET | `/health` | Health check |

### Example: Upload
```bash
curl -X POST http://localhost:8000/upload \
  -H "X-API-Key: your-api-key" \
  -F "file=@document.pdf"
```

### Example: Query
```bash
curl -X POST http://localhost:8000/query \
  -H "X-API-Key: your-api-key" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the main topic of the document?"}'
```

---

## 🧪 Run Tests
```bash
pytest tests/ -v
```

---

## 🌐 Deploy to AWS EC2

See [`docs/deploy.md`](docs/deploy.md) for step-by-step EC2 deployment with RDS + S3.

---

## 👩‍💻 Author

**Veda R** — [LinkedIn](https://linkedin.com/in/veda123) | [GitHub](https://github.com/mono-xyxy)
