# Loom Video Script (8-10 minutes)

## Preparation Checklist
- [ ] Close unnecessary browser tabs
- [ ] Clean terminal history
- [ ] Test microphone
- [ ] Ensure good lighting (if using camera)
- [ ] Have PDFs ready in sample_contracts/
- [ ] Start with clean database (`make clean && make up`)

## Script (Follow this flow)

### Introduction (30 seconds)
"Hi! I'm [Your Name], and I've built a Contract Intelligence API for the AI Developer assignment. This system uses GPT-3.5 and RAG to analyze legal contracts, extract data, answer questions, and detect risks. Let me walk you through it."

### 1. Starting the Application (1 minute)
```bash
# Show terminal
cd contract-intelligence-api

# Show the make up command
make up

# While it starts, explain:
"I'm using Docker Compose with three services:
- FastAPI application
- PostgreSQL database  
- Redis for caching

The Makefile handles initialization automatically."

# Once started:
"Let's verify it's running..."
curl http://localhost:8000/healthz
```

### 2. Swagger Documentation (1 minute)
```
# Open browser
http://localhost:8000/docs

"Here's the interactive API documentation. We have:
- /ingest for uploading PDFs
- /extract for field extraction
- /ask for Q&A with citations
- /audit for risk detection
- /metrics for monitoring
- And a streaming endpoint for real-time responses"
```

### 3. Live PDF Ingestion (1.5 minutes)
```bash
# In Swagger, go to POST /ingest/

"I'll upload two sample contracts - an NDA and a Service Agreement."

[Upload files via Swagger UI]

"The system extracts text, creates chunks, generates embeddings, and stores everything in PostgreSQL. Notice it returns document IDs that we'll use for subsequent operations."

[Show response with document_ids]
```

### 4. Field Extraction (1 minute)
```bash
# Use POST /extract/

"Now let's extract structured fields from the NDA."

[Paste document_id, execute]

"The system uses GPT-3.5 with a carefully crafted prompt to extract:
- Parties
- Dates
- Terms
- Liability caps
- Signatories
All returned in structured JSON."

[Show response]
```

### 5. Q&A with Citations (1.5 minutes)
```bash
# Use POST /ask/

"Let's ask: 'What is the termination notice period?'"

[Enter question and document_id, execute]

"The system:
1. Generates an embedding for the question
2. Searches vector store for relevant chunks
3. Constructs context from top results
4. Asks GPT-3.5 for an answer
5. Returns answer WITH citations showing exact page and location"

[Show response with citations]
```

### 6. Contract Audit (1 minute)
```bash
# Use POST /audit/

"Now for risk detection. The audit system uses rule-based pattern matching to find risky clauses."

[Execute audit]

"It found:
- Auto-renewal with short notice (high severity)
- Broad indemnification clause (high severity)
- Missing termination clause (medium severity)

Each finding includes the evidence text and page number."
```

### 7. Rule Engine Fallback (45 seconds)
```bash
# Stop terminal and show code

"Let me show the rule engine fallback..."

# Open app/services/audit_service.py

"The audit system works without OpenAI - it's pure regex patterns. This means:
- No API costs for auditing
- Deterministic results
- Works even if OpenAI is down

The rules are customizable and we can add more patterns easily."
```

### 8. Metrics Endpoint (30 seconds)
```bash
# Go back to Swagger
# Use GET /metrics/

"Here's our monitoring endpoint showing:
- Total documents processed
- Pages analyzed
- Audit findings by severity
- Document status distribution"

[Show metrics response]
```

### 9. Logs & PII Redaction (30 seconds)
```bash
# Show terminal logs

"All operations are logged. In production, we'd implement PII redaction using regex patterns to remove emails, phone numbers, SSNs, etc. The structure is in place - here's where it would happen..."

[Briefly show logging in code if time allows]
```

### 10. Tests (1.5 minutes)
```bash
# Open IDE/editor
# Show tests/ directory

"I've written comprehensive tests covering:
- API endpoints
- Service layer logic
- Edge cases

Let me run them..."

make test

"All passing! Let me explain one edge case..."

[Open tests/test_api.py or tests/test_services.py]

"This test handles the case where someone tries to extract from a non-existent document. We return a proper 404 with a helpful message rather than crashing."

[Show the test code briefly]
```

### 11. Architecture Overview (30 seconds)
```bash
# Open docs/design.md or show README architecture diagram

"Quick architecture overview:
- FastAPI handles requests
- Services layer contains business logic
- OpenAI for extraction and Q&A
- FAISS for vector search
- PostgreSQL for persistence
- Everything containerized with Docker"
```

### Closing (30 seconds)
"That's the Contract Intelligence API! Key highlights:
- Production-ready code with error handling
- Comprehensive documentation
- Incremental Git history
- Tests with edge case handling
- Docker setup that works out of the box

Thank you for reviewing my submission!"

## Post-Recording Checklist
- [ ] Video is 8-10 minutes (not shorter or longer)
- [ ] Audio is clear
- [ ] Screen is visible (not too small)
- [ ] All features demonstrated
- [ ] At least one edge case explained
- [ ] Professional tone maintained
- [ ] Upload to Loom
- [ ] Get shareable link
- [ ] Test link in incognito mode