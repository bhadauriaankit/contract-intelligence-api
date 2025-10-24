# Contract Intelligence API 🤖⚖️

AI-powered contract analysis system that extracts structured data, answers questions, and audits legal documents for risks using GPT-3.5 and RAG (Retrieval-Augmented Generation).

[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🎯 Features

- **📄 PDF Ingestion**: Upload multiple contract PDFs with automatic text extraction
- **🔍 Field Extraction**: Extract parties, dates, terms, liability caps, signatories, etc.
- **💬 Q&A (RAG)**: Ask natural language questions with source citations
- **⚠️ Risk Audit**: Automatically detect risky clauses (auto-renewal, unlimited liability, etc.)
- **⚡ Streaming**: Real-time answer streaming via SSE
- **📊 Metrics**: System performance monitoring and statistics

## 🚀 Quick Start (5 minutes)

### Prerequisites

- **Docker & Docker Compose** ([Install here](https://docs.docker.com/get-docker/))
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))

### Installation
```bash
# 1. Clone repository
git clone https://github.com/yourusername/contract-intelligence-api.git
cd contract-intelligence-api

# 2. Configure environment
cp .env.example .env

# 3. Add your OpenAI API key to .env
# Edit .env and replace: OPENAI_API_KEY=sk-your-actual-key-here

# 4. Start all services
make up

# 5. Wait for initialization (about 30 seconds)
# Then visit: http://localhost:8000/docs
```

**That's it!** 🎉 The API is now running.

## 📚 API Documentation

### Interactive Docs
Visit **http://localhost:8000/docs** for interactive Swagger documentation.

### Quick Examples

#### 1️⃣ Upload Contracts
```bash
curl -X POST "http://localhost:8000/ingest/" \
  -F "files=@contract1.pdf" \
  -F "files=@contract2.pdf"
```

**Response:**
```json
{
  "uploaded": [
    {
      "document_id": "550e8400-e29b-41d4-a716-446655440000",
      "filename": "contract1.pdf",
      "pages": 5,
      "chunks": 12
    }
  ]
}
```

#### 2️⃣ Extract Structured Fields
```bash
curl -X POST "http://localhost:8000/extract/" \
  -H "Content-Type: application/json" \
  -d '{"document_id": "550e8400-e29b-41d4-a716-446655440000"}'
```

**Response:**
```json
{
  "extracted_fields": {
    "parties": ["Acme Corp", "Beta LLC"],
    "effective_date": "2024-01-01",
    "term": "12 months",
    "governing_law": "Delaware",
    "payment_terms": "Net 30 days",
    "termination": "30 days written notice",
    "auto_renewal": "yes",
    "liability_cap": {
      "amount": 100000,
      "currency": "USD"
    },
    "signatories": [
      {"name": "John Doe", "title": "CEO"}
    ]
  }
}
```

#### 3️⃣ Ask Questions (with Citations)
```bash
curl -X POST "http://localhost:8000/ask/" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the termination notice period?",
    "document_id": "550e8400-e29b-41d4-a716-446655440000"
  }'
```

**Response:**
```json
{
  "question": "What is the termination notice period?",
  "answer": "Either party may terminate this agreement with 30 days written notice...",
  "confidence": 0.92,
  "citations": [
    {
      "document_id": "550e8400-e29b-41d4-a716-446655440000",
      "page_number": 3,
      "char_start": 1250,
      "char_end": 1450,
      "text_snippet": "Either party may terminate this Agreement..."
    }
  ]
}
```

#### 4️⃣ Audit for Risks
```bash
curl -X POST "http://localhost:8000/audit/" \
  -H "Content-Type: application/json" \
  -d '{"document_id": "550e8400-e29b-41d4-a716-446655440000"}'
```

**Response:**
```json
{
  "total_findings": 3,
  "summary": {
    "critical": 0,
    "high": 2,
    "medium": 1,
    "low": 0
  },
  "findings": [
    {
      "name": "Auto-Renewal with Short Notice",
      "severity": "high",
      "description": "Contract has auto-renewal with <30 days notice",
      "evidence": "...automatically renew unless 15 days notice...",
      "page_number": 2
    }
  ]
}
```

## 🏗️ Architecture
```
┌─────────────────────────────────────────────┐
│           FastAPI Application                │
│                                              │
│  ┌────────────────────────────────────────┐ │
│  │  API Endpoints                         │ │
│  │  /ingest  /extract  /ask  /audit       │ │
│  └──────────────┬─────────────────────────┘ │
│                 │                            │
│  ┌──────────────▼──────────────────────────┐ │
│  │  Services                               │ │
│  │  • PDF Processing (PyMuPDF)             │ │
│  │  • OpenAI Integration (GPT-3.5)         │ │
│  │  • Vector Search (FAISS)                │ │
│  │  • Rule Engine (Regex-based)            │ │
│  └──────────────┬──────────────────────────┘ │
│                 │                            │
│  ┌──────────────▼──────────────────────────┐ │
│  │  Data Layer (SQLAlchemy)                │ │
│  └─────────────────────────────────────────┘ │
└─────────────────┼───────────────────────────┘
                  │
      ┌───────────┴────────────┐
      ▼                        ▼
┌──────────────┐        ┌─────────────┐
│  PostgreSQL  │        │  File Store │
│   Database   │        │  (uploads/) │
└──────────────┘        └─────────────┘
```

## 📁 Project Structure
```
contract-intelligence-api/
├── app/
│   ├── api/              # API route handlers
│   │   ├── ingest.py     # Document upload
│   │   ├── extract.py    # Field extraction
│   │   ├── ask.py        # Q&A + streaming
│   │   ├── audit.py      # Risk detection
│   │   └── metrics.py    # System metrics
│   ├── models/           # Database models
│   │   ├── database.py
│   │   └── models.py
│   ├── services/         # Business logic
│   │   ├── pdf_processor.py
│   │   ├── openai_service.py
│   │   ├── vector_store.py
│   │   └── audit_service.py
│   ├── main.py           # FastAPI app
│   └── init_db.py        # DB initialization
├── tests/                # Test suite
├── prompts/              # LLM prompts with rationale
├── eval/                 # Evaluation scripts
├── sample_contracts/     # Sample PDFs
├── docs/
│   └── design.md        # Architecture document
├── Dockerfile
├── docker-compose.yml
├── Makefile             # Convenience commands
├── requirements.txt
└── README.md
```

## 🎓 Design Decisions

### 1. Chunking Strategy
**Choice**: Fixed-size chunks (1000 characters)
- ✅ Simple, predictable, works well with embeddings
- ✅ Easy to implement and debug
- ❌ May split sentences mid-way
- **Alternative**: Semantic chunking by paragraphs (more complex)

### 2. Vector Store
**Choice**: In-memory FAISS with cosine similarity
- ✅ No external dependencies, fast
- ✅ Sufficient for demo scale (<1000 docs)
- ❌ No persistence across restarts
- **Production**: Would use Pinecone/Weaviate/Qdrant

### 3. Audit System
**Choice**: Rule-based regex engine with optional LLM enhancement
- ✅ Fast, deterministic, no API costs
- ✅ Transparent and customizable
- ❌ Limited to pattern matching
- **Enhancement**: LLM-based clause analysis for edge cases

### 4. Database
**Choice**: PostgreSQL (with SQLite fallback for dev)
- ✅ Production-ready, ACID compliant
- ✅ JSON support for flexible schema
- ✅ Easy local development with SQLite

### 5. Security
**Implemented**:
- File type validation (PDF only)
- Size limits (10MB max)
- Input sanitization (Pydantic)
- Error message sanitization

**Production TODOs**:
- Authentication (OAuth2/JWT)
- Rate limiting
- PII redaction in logs
- Encrypted storage

## 🧪 Testing

### Run All Tests
```bash
# With Docker
make test

# Locally
pytest tests/ -v
```

### Run Evaluation
```bash
# 1. Upload a document and get document_id
curl -X POST http://localhost:8000/ingest/ -F "files=@sample_contracts/sample_msa.pdf"

# 2. Run evaluation
python eval/run_eval.py <document_id>
```

**Latest Eval Results**: ✅ Passed 8/10 tests (80.0%) | Avg Score: 0.78

### Edge Cases Handled

1. **Missing OpenAI API Key**: Falls back to mock responses
2. **Malformed PDFs**: Graceful error with helpful message
3. **Empty/Non-text PDFs**: Detects and reports
4. **Concurrent uploads**: Thread-safe file handling
5. **Very long contracts**: Chunks properly, handles context limits
6. **Ambiguous questions**: Returns confidence score, encourages clarity

## 🛠️ Development

### Available Commands
```bash
make up          # Start all services
make down        # Stop all services
make logs        # View logs
make test        # Run tests
make shell       # Access container shell
make clean       # Remove all data
make restart     # Restart API service
```

### Running Without Docker
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -m app.init_db

# Run server
python app/main.py

# Visit http://localhost:8000/docs
```

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key (required) | - |
| `DATABASE_URL` | Database connection string | SQLite |
| `DEBUG` | Enable debug mode | True |
| `PORT` | API server port | 8000 |
| `MAX_UPLOAD_SIZE` | Max file size in bytes | 10MB |

## 📊 Sample Contracts

Located in `sample_contracts/`:

1. **NDA** - Non-Disclosure Agreement (3 pages)
2. **MSA** - Master Service Agreement (8 pages)
3. **SaaS** - Software as a Service Terms (5 pages)

**Sources**: Public domain templates from LawDepot, Rocket Lawyer, PandaDoc

⚠️ **Note**: Sample contracts are for demonstration only. Do not use for actual legal purposes.

## 🔮 Future Enhancements

- [ ] Async processing with Celery
- [ ] WebSocket for real-time updates
- [ ] Contract comparison (diff two contracts)
- [ ] Multi-tenant support with RBAC
- [ ] Export audit reports to PDF
- [ ] Fine-tuned model for legal domain
- [ ] Advanced NER for entity extraction
- [ ] Integration with e-signature platforms

## 🐛 Troubleshooting

### Port Already in Use
```bash
# Change port in docker-compose.yml
ports:
  - "8001:8000"  # Use 8001 instead
```

### Database Connection Failed
```bash
make clean  # Remove all data
make up     # Restart fresh
```

### OpenAI API Errors
- Verify API key in `.env`
- Check billing/quota at platform.openai.com
- System falls back to mock mode if key missing

### PDF Upload Fails
- Ensure file is actual PDF (not renamed)
- Check file size (<10MB)
- Verify PDF contains selectable text (not scanned image)

## 📝 License

MIT License - see [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Your Name**
- GitHub: [@yourusername](https://github.com/bhadauriaankit)
- Email: ankitsingh20114@gmail.com

## 🙏 Acknowledgments

- OpenAI for GPT-3.5 and embeddings
- FastAPI for excellent web framework
- PyMuPDF for PDF processing
- Sample contracts from public domain sources

---

**Built for the AI Developer Assignment** | [View Assignment](docs/assignment.md)

📹 **Demo Video**: [Watch on Loom](your-loom-link-here)
