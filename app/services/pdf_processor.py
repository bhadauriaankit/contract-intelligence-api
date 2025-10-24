import PyPDF2
import fitz  # PyMuPDF
import os
import uuid
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)

class PDFProcessor:
    def __init__(self, upload_dir: str = "./uploads"):
        self.upload_dir = upload_dir
        os.makedirs(upload_dir, exist_ok=True)
    
    def save_pdf(self, file_content: bytes, filename: str) -> tuple:
        """Save uploaded PDF and return file info"""
        document_id = str(uuid.uuid4())
        file_path = os.path.join(self.upload_dir, f"{document_id}.pdf")
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        file_size = len(file_content)
        return document_id, file_path, file_size
    
    def extract_text_pymupdf(self, file_path: str) -> Dict:
        """Extract text from PDF using PyMuPDF"""
        try:
            doc = fitz.open(file_path)
            text_content = ""
            page_texts = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                page_text = page.get_text()
                page_texts.append({
                    "page_number": page_num + 1,
                    "text": page_text,
                    "char_count": len(page_text)
                })
                text_content += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
            doc.close()
            
            return {
                "text_content": text_content,
                "page_count": len(page_texts),
                "pages": page_texts
            }
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise
    
    def create_chunks(self, text_content: str, pages: List[Dict], chunk_size: int = 1000) -> List[Dict]:
        """Split text into chunks for embedding"""
        chunks = []
        current_chunk = ""
        current_page = 1
        char_start = 0
        chunk_index = 0
        
        for page in pages:
            page_text = page["text"]
            page_num = page["page_number"]
            
            # Simple chunking by size
            words = page_text.split()
            for word in words:
                if len(current_chunk) + len(word) + 1 > chunk_size:
                    # Save current chunk
                    chunks.append({
                        "chunk_index": chunk_index,
                        "chunk_text": current_chunk.strip(),
                        "page_number": current_page,
                        "char_start": char_start,
                        "char_end": char_start + len(current_chunk)
                    })
                    chunk_index += 1
                    char_start += len(current_chunk)
                    current_chunk = word + " "
                    current_page = page_num
                else:
                    current_chunk += word + " "
        
        # Add last chunk
        if current_chunk.strip():
            chunks.append({
                "chunk_index": chunk_index,
                "chunk_text": current_chunk.strip(),
                "page_number": current_page,
                "char_start": char_start,
                "char_end": char_start + len(current_chunk)
            })
        
        return chunks