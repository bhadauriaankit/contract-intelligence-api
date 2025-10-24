import numpy as np
from typing import List, Dict, Tuple
import logging
from sqlalchemy.orm import Session
from app.models.models import DocumentChunk
import json

logger = logging.getLogger(__name__)

class VectorStore:
    """Simple vector store using cosine similarity"""
    
    def __init__(self):
        self.dimension = 1536  # OpenAI embedding dimension
    
    def cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Calculate cosine similarity between two vectors"""
        vec1 = np.array(vec1)
        vec2 = np.array(vec2)
        
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def search(
        self,
        query_embedding: List[float],
        db: Session,
        document_id: str = None,
        top_k: int = 5
    ) -> List[Dict]:
        """
        Search for most relevant chunks
        """
        query = db.query(DocumentChunk)
        
        if document_id:
            query = query.filter(DocumentChunk.document_id == document_id)
        
        chunks = query.all()
        
        if not chunks:
            return []
        
        # Calculate similarities
        results = []
        for chunk in chunks:
            if chunk.embedding:
                try:
                    embedding = json.loads(chunk.embedding) if isinstance(chunk.embedding, str) else chunk.embedding
                    similarity = self.cosine_similarity(query_embedding, embedding)
                    
                    results.append({
                        "chunk_id": chunk.id,
                        "document_id": chunk.document_id,
                        "chunk_text": chunk.chunk_text,
                        "page_number": chunk.page_number,
                        "char_start": chunk.char_start,
                        "char_end": chunk.char_end,
                        "similarity": float(similarity)
                    })
                except Exception as e:
                    logger.error(f"Error processing chunk {chunk.id}: {str(e)}")
                    continue
        
        # Sort by similarity and return top_k
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]
    
    def store_embeddings(self, db: Session, document_id: str, embeddings: List[List[float]]):
        """Store embeddings for document chunks"""
        chunks = db.query(DocumentChunk).filter(
            DocumentChunk.document_id == document_id
        ).order_by(DocumentChunk.chunk_index).all()
        
        for chunk, embedding in zip(chunks, embeddings):
            chunk.embedding = json.dumps(embedding)
        
        db.commit()
        logger.info(f"Stored {len(embeddings)} embeddings for document {document_id}")