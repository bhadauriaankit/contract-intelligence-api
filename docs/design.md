# Contract Intelligence API - Design Document

## Architecture Overview
```
┌──────────────┐
│   Client     │
└──────┬───────┘
       │
       │ HTTP/REST
       ▼
┌─────────────────────────────────────────────┐
│           FastAPI Application                │
│  ┌────────────────────────────────────────┐ │
│  │  API Layer (Routers)                   │ │
│  │  - ingest.py  - extract.py             │ │
│  │  - ask.py     - audit.py               │ │
│  │  - metrics.py                          │ │
│  └────────────────┬───────────────────────┘ │
│                   │                          │
│  ┌────────────────▼───────────────────────┐ │
│  │  Service Layer                         │ │
│  │  - PDF Processor                       │ │
│  │  - OpenAI Service (LLM + Embeddings)   │ │
│  │  - Vector Store (FAISS)                │ │
│  │  - Audit Service (Rule Engine)         │ │
│  └────────────────┬───────────────────────┘ │
│                   │                          │
│  ┌────────────────▼───────────────────────┐ │
│  │  Data Layer                            │ │
│  │  - SQLAlchemy ORM                      │ │
│  │  - Models (Document, Chunk, etc.)      │ │
│  └────────────────┬───────────────────────┘ │
└───────────────────┼─────────────────────────┘
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
┌──────────────┐        ┌──────────────┐
│  PostgreSQL  │        │   File       │
│  Database    │        │   Storage    │
└──────────────┘        └──────────────┘
```

## Data Model
```sql
-- Documents table
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR UNIQUE,
    filename VARCHAR,
    file_path VARCHAR,
    file_size INTEGER,
    upload_date TIMESTAMP,
    processed INTEGER,  -- 0=pending, 1=processing, 2=completed, 3=failed
    text_content TEXT,
    page_count INTEGER,
    metadata JSONB
);

-- Document chunks (for RAG)
CREATE TABLE document_chunks (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR REFERENCES documents(document_id),
    chunk_index INTEGER,
    chunk_text TEXT,
    page_number INTEGER,
    char_start INTEGER,
    char_end INTEGER,
    embedding JSONB  -- Vector stored as JSON
);

-- Extracted fields
CREATE TABLE extracted_fields (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR REFERENCES documents(document_id),
    field_name VARCHAR,
    field_value TEXT,
    confidence FLOAT,
    extracted_at TIMESTAMP
);

-- Audit findings
CREATE TABLE audit_findings (
    id SERIAL PRIMARY KEY,
    document_id VARCHAR REFERENCES documents(document_id),
    finding_type VARCHAR,
    severity VARCHAR,  -- critical, high, medium, low
    description TEXT,
    evidence TEXT,
    page_number INTEGER,
    created_at TIMESTAMP
);
```

## Component Details

### 1. PDF Processing

**Technology**: PyMuPDF (fitz)

**Flow**:
1. Receive uploaded PDF
2. Generate unique document_id (UUID)
3. Save to disk (`uploads/{document_id}.pdf`)
4. Extract text page-by-page
5. Create chunks (1000 char windows)
6. Store in database

**Chunking Logic**:
- Fixed-size chunks (1000 characters)
- Preserve page boundaries
- Track char offsets for citations
- Simple word-based splitting

**Alternative Considered**: Semantic chunking (by paragraphs/sections)
- **Pros**: More coherent chunks
- **Cons**: Complex, variable sizes, harder to implement
- **Decision**: Fixed-size for MVP simplicity

### 2. Field Extraction

**Technology**: OpenAI GPT-3.5-turbo

**Approach**: Prompt-based extraction with structured JSON output

**Prompt Strategy**:
```
System: You are a legal contract analysis expert.
User: Analyze this contract and extract [list of fields]...
      Return ONLY valid JSON.
```

**Fields Extracted**:
- parties[] - Company names
- effective_date - YYYY-MM-DD
- term - Duration string
- governing_law - Jurisdiction
- payment_terms - Payment conditions
- termination - Termination clauses
- auto_renewal - yes/no/unclear
- confidentiality - yes/no/unclear
- indemnity - Description
- liability_cap - {amount, currency}
- signatories[] - [{name, title}]

**Fallback**: Mock extraction when API unavailable

**Confidence Scoring**: Fixed 0.85 (could enhance with validation checks)

### 3. RAG Q&A System

**Vector Database**: In-memory FAISS

**Embedding Model**: text-embedding-ada-002 (1536 dimensions)

**Retrieval Flow**:
1. User asks question
2. Generate question embedding
3. Cosine similarity search across chunks
4. Retrieve top-K (default 5) chunks
5. Construct context from chunks
6. Send to GPT-3.5 with context
7. Return answer + citations

**Citation Format**:
```json
{
  "document_id": "abc123",
  "page_number": 3,
  "char_start": 1250,
  "char_end": 1450,
  "text_snippet": "..."
}
```

**Limitations**:
- In-memory only (no persistence)
- Linear scan (O(n) search)
- No hybrid search (semantic + keyword)

**Production Enhancement**:
- Use Pinecone/Weaviate
- Add BM25 for hybrid search
- Implement query expansion

### 4. Audit System

**Approach**: Rule-based regex pattern matching

**Rules Implemented**:
1. **Auto-Renewal with Short Notice** (High)
   - Pattern: `auto.*renew|automatic.*renewal`
   - Anti-pattern: `60|90|120 days notice`
   
2. **Unlimited Liability** (Critical)
   - Pattern: `unlimited liability`
   - Anti-pattern: `limited to|capped at`

3. **Broad Indemnification** (High)
   - Pattern: `indemnify.*all|hold harmless.*all`
   
4. **Missing Termination** (Medium)
   - Absence check: No "termination" mentions

5. **Unilateral Changes** (High)
   - Pattern: `may.*modify|sole discretion`
   - Anti-pattern: `mutual consent|both parties`

6. **Short Payment Terms** (Medium)
   - Pattern: `due.*[1-7] days|immediately`

**Rule Engine Design**:
```python
{
  "id": "rule_id",
  "name": "Human-readable name",
  "severity": "critical|high|medium|low",
  "patterns": [...], 
  "anti_patterns": [...],  
  "description": "..."
}
```

**Advantages**:
- Fast (no API calls)
- Deterministic
- No costs
- Customizable

**Limitations**:
- Regex limitations (complex legal language)
- False positives possible
- Requires manual rule maintenance

**Enhancement**: Add LLM-based secondary validation

### 5. Streaming

**Technology**: Server-Sent Events (SSE)

**Implementation**:
- FastAPI StreamingResponse
- Async generator yields tokens
- Client receives real-time updates

**Format**:
```
data: {"token": "The "}
data: {"token": "contract "}
data: {"token": "term "}
...
data: {"citations": [...], "done": true}
```

### 6. Metrics & Monitoring

**Metrics Tracked**:
- Total documents ingested
- Pages processed
- Extractions performed
- Audit findings (by severity)
- Document status distribution

**Future**:
- Request latency
- Error rates
- API usage by endpoint
- Cache hit rates

## Security Considerations

### Current Implementation:
1. **File Validation**: Only PDFs accepted
2. **Size Limits**: 10MB max per file
3. **Input Sanitization**: Pydantic models
4. **Error Handling**: No stack traces in responses

### Production TODOs:
- [ ] Authentication (OAuth2/JWT)
- [ ] Rate limiting (per user/IP)
- [ ] PII redaction in logs
- [ ] Encrypted file storage
- [ ] HTTPS only
- [ ] CORS configuration
- [ ] SQL injection protection (using ORM)
- [ ] Virus scanning for uploads

## Performance Considerations

### Current Bottlenecks:
1. **Sequential PDF processing** - Could parallelize
2. **OpenAI API latency** - 1-3 seconds per call
3. **Linear vector search** - O(n) complexity
4. **Synchronous endpoints** - Blocking operations

### Optimizations:
1. **Caching**:
   - Cache embeddings (Redis)
   - Cache extraction results
   - HTTP response caching

2. **Async Processing**:
   - Celery for background jobs
   - WebSocket for progress updates
   - Batch processing

3. **Database**:
   - Indexed queries
   - Connection pooling
   - Read replicas

4. **Vector Search**:
   - HNSW algorithm (approximate NN)
   - GPU acceleration
   - Sharding for scale

## Deployment Strategy

### Development:
- Docker Compose
- SQLite database
- Local file storage

