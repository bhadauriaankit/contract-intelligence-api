## Overview

This directory contains evaluation scripts and test sets for assessing the Q&A system's accuracy.

## Files

- `qa_eval_set.json`: Test questions with expected answer patterns
- `run_eval.py`: Evaluation script
- `eval_results.json`: Latest evaluation results (generated)

## Running Evaluation

### 1. Start the API
```bash
make up
```

### 2. Ingest a test document
```bash
curl -X POST "http://localhost:8000/ingest/" \
  -F "files=@sample_contracts/sample_msa.pdf"

# Note the document_id from the response
```

### 3. Run evaluation
```bash
python eval/run_eval.py <document_id>
```

### Example Output
````
==============================================================
Running Q&A Evaluation
Document ID: abc-123-def
==============================================================

Running test 1: What is the contract term?
  ✓ Score: 1.00
Running test 2: Who are the parties to this agreement?
  ✓ Score: 0.75
...

==============================================================
EVALUATION SUMMARY
==============================================================
Total Tests: 10
Passed: 8 (80.0%)
Failed: 2
Average Score: 0.78

By Difficulty:
  Easy: 3/3 passed (avg: 0.95)
  Medium: 4/5 passed (avg: 0.75)
  Hard: 1/2 passed (avg: 0.60)

📊 ONE-LINE SUMMARY:
Passed 8/10 tests (80.0%) | Avg Score: 0.78