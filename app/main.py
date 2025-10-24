from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import logging
from app.api import ingest
from app.api import extract
from app.api import ask
from app.api import audit
from app.api import metrics
from dotenv import load_dotenv
load_dotenv()
# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Contract Intelligence API",
    description="AI-powered contract analysis and Q&A system",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {"message": "Contract Intelligence API is running"}

@app.get("/healthz")
async def health_check():
    return {"status": "healthy", "service": "contract-intelligence-api"}

app.include_router(ingest.router)
app.include_router(extract.router)
app.include_router(ask.router)
app.include_router(audit.router) 
app.include_router(metrics.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)