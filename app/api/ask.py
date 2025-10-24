from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from app.models.database import get_db
from app.models.models import Document
from app.services.openai_service import OpenAIService
from app.services.vector_store import VectorStore
import logging
from fastapi.responses import StreamingResponse
import asyncio
import json
logger = logging.getLogger(__name__)
router = APIRouter(prefix="/ask", tags=["Q&A"])

openai_service = OpenAIService()
vector_store = VectorStore()

class Citation(BaseModel):
    document_id: str
    page_number: int
    char_start: int
    char_end: int
    text_snippet: str

class AskRequest(BaseModel):
    question: str
    document_id: Optional[str] = None
    top_k: int = 5

class AskResponse(BaseModel):
    question: str
    answer: str
    confidence: float
    citations: List[Citation]

@router.post("/", response_model=AskResponse)
async def ask_question(
    request: AskRequest,
    db: Session = Depends(get_db)
):
    """
    Ask a question about uploaded contracts
    Returns answer with citations
    """
    
    try:
        # Generate embedding for the question
        question_embedding = openai_service.generate_embeddings([request.question])[0]
        
        # Search for relevant chunks
        relevant_chunks = vector_store.search(
            query_embedding=question_embedding,
            db=db,
            document_id=request.document_id,
            top_k=request.top_k
        )
        
        if not relevant_chunks:
            raise HTTPException(
                status_code=404,
                detail="No relevant information found in the documents"
            )
        
        # Prepare context from relevant chunks
        context = "\n\n".join([
            f"[Document: {chunk['document_id']}, Page: {chunk['page_number']}]\n{chunk['chunk_text']}"
            for chunk in relevant_chunks
        ])
        
        # Generate answer using OpenAI
        result = openai_service.answer_question(request.question, context)
        
        # Prepare citations
        citations = []
        for chunk in relevant_chunks[:3]:  # Top 3 most relevant
            citations.append(Citation(
                document_id=chunk["document_id"],
                page_number=chunk["page_number"],
                char_start=chunk["char_start"],
                char_end=chunk["char_end"],
                text_snippet=chunk["chunk_text"][:200] + "..."
            ))
        
        return AskResponse(
            question=request.question,
            answer=result["answer"],
            confidence=result["confidence"],
            citations=citations
        )

    except Exception as e:
        logger.error(f"Error processing question: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")
from fastapi.responses import StreamingResponse
import asyncio
import json

@router.get("/stream")
async def ask_question_stream(
    question: str,
    document_id: str = None,
    db: Session = Depends(get_db)
):
    """
    Stream answer tokens via Server-Sent Events
    """
    
    async def generate_stream():
        try:
            # Generate embedding for the question
            question_embedding = openai_service.generate_embeddings([question])[0]
            
            # Search for relevant chunks
            relevant_chunks = vector_store.search(
                query_embedding=question_embedding,
                db=db,
                document_id=document_id,
                top_k=5
            )
            
            if not relevant_chunks:
                yield f"data: {json.dumps({'error': 'No relevant information found'})}\n\n"
                return
            
            # Prepare context
            context = "\n\n".join([
                f"[Document: {chunk['document_id']}, Page: {chunk['page_number']}]\n{chunk['chunk_text']}"
                for chunk in relevant_chunks
            ])
            
            # Get answer
            result = openai_service.answer_question(question, context)
            answer = result["answer"]
            
            # Stream word by word
            words = answer.split()
            for word in words:
                yield f"data: {json.dumps({'token': word + ' '})}\n\n"
                await asyncio.sleep(0.05)  # Simulate streaming
            
            # Send citations at the end
            citations = []
            for chunk in relevant_chunks[:3]:
                citations.append({
                    "document_id": chunk["document_id"],
                    "page_number": chunk["page_number"],
                    "text_snippet": chunk["chunk_text"][:200]
                })
            
            yield f"data: {json.dumps({'citations': citations, 'done': True})}\n\n"
            
        except Exception as e:
            logger.error(f"Error in streaming: {str(e)}")
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate_stream(),
        media_type="text/event-stream"
    )