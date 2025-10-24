# Contract Intelligence API

AI-powered contract analysis system that extracts structured data, answers questions, and audits legal documents for risks.

## Features

- **PDF Ingestion**: Upload multiple contract PDFs
- **Field Extraction**: Extract parties, dates, terms, liability caps, etc.
- **Q&A (RAG)**: Ask questions with source citations
- **Risk Audit**: Detect risky clauses automatically
- **Streaming**: Real-time answer streaming
- **Metrics**: System performance monitoring

## Tech Stack

- **Backend**: FastAPI (Python 3.11)
- **Database**: PostgreSQL (with SQLite fallback)
- **AI**: OpenAI GPT-3.5 & Embeddings
- **Vector Store**: FAISS (in-memory)
- **Deployment**: Docker & Docker Compose

## Quick Start

### Prerequisites

- Docker & Docker Compose
- OpenAI API Key ([Get one here](https://platform.openai.com/api-keys))

### Setup

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd contract-intelligence-api
```


2. **Set OpenAI API Key**
```bash
# Edit .env file
OPENAI_API_KEY=sk-your-actual-key-here
```

3. **Start services**
```bash
make up
```

4. **Access API**
- Swagger Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/healthz
- Metrics: http://localhost:8000/metrics

## API Endpoints

### 1. Ingest Documents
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
      "document_id": "abc123",
      "filename": "contract1.pdf",
      "pages": 5,
      "chunks": 12
    }
  ],
  "failed": []
}
```

### 2. Extract Fields
```bash
curl -X POST "http://localhost:8000/extract/" \
  -H "Content-Type: application/json" \
  -d '{"document_id": "abc123"}'
```

**Response:**
```json
{
  "document_id": "abc123",
  "filename": "contract1.pdf",
  "extracted_fields": {
    "parties": ["Company A", "Company B"],
    "effective_date": "2024-01-01",
    "term": "12 months",
    "governing_law": "Delaware",
    "liability_cap": {
      "amount": 100000,
      "currency": "USD"
    }
  }
}
```

### 3. Ask Questions
```bash
curl -X POST "http://localhost:8000/ask/" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the termination notice period?",
    "document_id": "abc123",
    "top_k": 5
  }'
```

**Response:**
```json
{
  "question": "What is the termination notice period?",
  "answer": "The termination notice period is 30 days...",
  "confidence": 0.92,
  "citations": [
    {
      "document_id": "abc123",
      "page_number": 3,
      "char_start": 1250,
      "char_end": 1450,
      "text_snippet": "Either party may terminate..."
    }
  ]
}
```

### 4. Audit Contract
```bash
curl -X POST "http://localhost:8000/audit/" \
  -H "Content-Type: application/json" \
  -d '{"document_id": "abc123"}'
```

**Response:**
```json
{
  "document_id": "abc123",
  "filename": "contract1.pdf",
  "total_findings": 3,
  "findings": [
    {
      "finding_type": "auto_renewal_short_notice",
      "name": "Auto-Renewal with Short Notice",
      "severity": "high",
      "description": "Contract has auto-renewal with <30 days notice",
      "evidence": "...automatically renew unless 15 days notice...",
      "page_number": 2
    }
  ],
  "summary": {
    "critical": 0,
    "high": 2,
    "medium": 1,
    "low": 0
  }
}
```

### 5. Stream Answers
```bash
curl "http://localhost:8000/ask/stream?question=What%20is%20the%20term&document_id=abc123"
```

### 6. Get Metrics
```bash
curl "http://localhost:8000/metrics/"
```

## Project Structure
```
contract-intelligence-api/
├── app/
│   ├── api/
│   │   ├── ingest.py       # Document upload
│   │   ├── extract.py      # Field extraction
│   │   ├── ask.py          # Q&A endpoints
│   │   ├── audit.py        # Risk auditing
│   │   └── metrics.py      # System metrics
│   ├── models/
│   │   ├── database.py     # DB connection
│   │   └── models.py       # SQLAlchemy models
│   ├── services/
│   │   ├── pdf_processor.py    # PDF handling
│   │   ├── openai_service.py   # OpenAI integration
│   │   ├── vector_store.py     # Embeddings search
│   │   └── audit_service.py    # Rule engine
│   ├── main.py             # FastAPI app
│   └── init_db.py          # DB initialization
├── tests/
│   ├── conftest.py
│   ├── test_api.py
│   └── test_services.py
├── prompts/                # LLM prompts (see below)
├── eval/                   # Evaluation scripts (see below)
├── sample_contracts/       # Sample PDFs
├── docs/
│   └── design.md          # Architecture doc
├── Dockerfile
├── docker-compose.yml
├── Makefile
├── requirements.txt
└── README.md
```

## Design Decisions

### 1. Chunking Strategy
- **Fixed-size chunks** (1000 chars) with page tracking
- **Rationale**: Simple, predictable, works well with embeddings
- **Trade-off**: May split sentences; alternative would be semantic chunking

### 2. Vector Store
- **In-memory FAISS** with cosine similarity
- **Rationale**: Fast, no external dependencies, sufficient for demo
- **Production**: Would use Pinecone/Weaviate for scale

### 3. Rule Engine Fallback
- **Regex-based audit** rules independent of LLM
- **Rationale**: Deterministic, fast, no API costs
- **Enhancement**: Could add LLM-based clause analysis

### 4. Database
- **SQLite for development**, PostgreSQL for production
- **Rationale**: Easy setup, production-ready schema
- **Schema**: Documents → Chunks (1:N), Extracted Fields (1:N)

### 5. Security
- PII redaction in logs (would implement with regex)
- File size limits (10MB)
- Input validation on all endpoints

## Sample Contracts

Located in `sample_contracts/`:
1. **NDA** - Standard Non-Disclosure Agreement
2. **MSA** - Master Service Agreement
3. **SaaS Agreement** - Software as a Service Terms

*Note: All contracts are publicly available samples, no proprietary data.*

## Development Commands
```bash
# Start services
make up

# Stop services
make down

# View logs
make logs

# Run tests
make test

# Access container shell
make shell

# Clean everything
make clean

# Rebuild
make build
```

## Running Without Docker
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt

# Initialize database
python -m app.init_db

# Run app
python app/main.py
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `OPENAI_API_KEY` | OpenAI API key | Required |
| `DATABASE_URL` | PostgreSQL connection string | SQLite fallback |
| `DEBUG` | Enable debug mode | True |
| `PORT` | API port | 8000 |

## Testing
```bash
# Run all tests
pytest tests/ -v

# Run specific test
pytest tests/test_api.py::test_health_check -v

# With coverage
pytest tests/ --cov=app --cov-report=html
```

## Known Limitations

1. **OpenAI Dependency**: Requires API key; mock mode available
2. **Memory-based Vector Store**: Not suitable for >1000 documents
3. **No Authentication**: Add OAuth2/JWT for production
4. **Single-threaded**: Add Celery for async processing
5. **Limited PDF Support**: Works best with text-based PDFs

## Future Enhancements

- [ ] Bulk document processing with Celery
- [ ] Multi-tenant support
- [ ] Advanced NER for entity extraction
- [ ] Comparison mode (diff two contracts)
- [ ] Export findings to PDF report
- [ ] WebSocket for real-time updates
- [ ] Caching layer with Redis

## Troubleshooting

### Port already in use
```bash
# Change port in docker-compose.yml
ports:
  - "8001:8000"  # Use 8001 instead
```

### Database connection failed
```bash
# Reset database
make clean
make up
```

### OpenAI API errors
- Verify API key in `.env`
- Check API quota/billing
- Falls back to mock mode if key missing

## License

MIT License - see LICENSE file

## Contact

For questions about this assignment: [Your Email]