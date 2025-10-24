Before submitting, ensure you've completed all requirements:

## ✅ Code Repository

- [ ] GitHub repository created (not GitLab/Bitbucket)
- [ ] All code committed with meaningful messages
- [ ] No single mega-commit (incremental history visible)
- [ ] No secrets in repository (.env not committed)
- [ ] Requirements.txt is complete and tested

## ✅ Core Features

- [ ] POST /ingest - Upload multiple PDFs
- [ ] POST /extract - Extract all required fields
- [ ] POST /ask - Q&A with citations
- [ ] POST /audit - Risk detection
- [ ] GET /ask/stream - Streaming responses
- [ ] GET /healthz - Health check
- [ ] GET /metrics - System metrics
- [ ] GET /docs - Swagger documentation

## ✅ Documentation

- [ ] README.md with setup instructions
- [ ] API examples with curl commands
- [ ] Design document (≤2 pages)
- [ ] Architecture diagram included
- [ ] prompts/ folder with all prompts
- [ ] eval/ folder with evaluation script
- [ ] Trade-offs documented

## ✅ Docker

- [ ] Dockerfile present and working
- [ ] docker-compose.yml configured
- [ ] Makefile with `make up` command
- [ ] All services start correctly
- [ ] Database migrations run automatically

## ✅ Testing

- [ ] Tests directory with test files
- [ ] Tests pass (`pytest tests/`)
- [ ] Edge cases handled and documented
- [ ] One edge case explained in detail

## ✅ Loom Video (8-10 minutes)
- [ ] Shows `make up` command running
- [ ] Demonstrates Swagger docs at /docs
- [ ] Ingests 2-3 PDFs live
- [ ] Calls /extract endpoint with results
- [ ] Calls /ask endpoint with question
- [ ] Calls /audit endpoint showing findings
- [ ] Shows rule engine fallback behavior
- [ ] Demonstrates PII redaction in logs (or explains implementation)
- [ ] Shows /metrics endpoint
- [ ] Opens tests directory and runs them
- [ ] Explains one edge case in detail
- [ ] Clear audio and screen visibility
- [ ] Professional presentation

## ✅ Sample Data

- [ ] 3-5 public contract PDFs included or linked
- [ ] Sources documented in README
- [ ] No proprietary/confidential data

## ✅ Evaluation

- [ ] eval/ folder with test cases
- [ ] Evaluation script runs successfully
- [ ] One-line score summary included in README

## ✅ Final Checks

- [ ] All endpoints return proper HTTP status codes
- [ ] Error messages are helpful
- [ ] Logs don't expose sensitive data
- [ ] Code is clean and readable
- [ ] No hardcoded credentials
- [ ] Comments explain complex logic
- [ ] API documentation is accurate
## 📤 Submission Process

1. **Push to GitHub**
```bash
   git push origin main
```

2. **Make repository public** (or share access with reviewer)

3. **Record Loom video**
   - Visit https://www.loom.com/
   - Use "Screen + Camera" mode
   - Test audio before recording
   - Keep it 8-10 minutes (not longer!)

4. **Submit via Google Form**
   - Form: https://forms.gle/Wdn86VmtvT5XKjDFA
   - Provide GitHub repository URL
   - Provide Loom video URL
   - Add any additional notes

## 💡 Pro Tips

- Test the entire flow one more time before submitting
- Watch your Loom video to ensure it's clear
- Check GitHub repository from incognito mode (ensure it's accessible)
- Have a backup plan if live demo fails (pre-recorded screenshots)
- Be confident and explain your thought process

## ⚠️ Common Mistakes to Avoid

- ❌ Repository is private and not accessible
- ❌ Docker doesn't start due to missing dependencies
- ❌ .env file missing (provide .env.example instead)
- ❌ Loom video is too long (>10 min) or too short (<8 min)
- ❌ Video has no audio or screen is not visible
- ❌ Tests don't run or fail
- ❌ README has incomplete setup instructions
- ❌ Single commit with all code (shows no development process)