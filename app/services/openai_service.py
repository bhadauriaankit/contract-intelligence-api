from openai import OpenAI
import os
import json
import logging
from typing import Dict, List
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class OpenAIService:
    def __init__(self):
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key or api_key == "your_openai_api_key_here":
            logger.warning("OpenAI API key not set. Using mock responses.")
            self.client = None
        else:
            self.client = OpenAI(api_key=api_key)
    
    def extract_contract_fields(self, text_content: str) -> Dict:
        """Extract structured fields from contract text"""
        
        if not self.client:
            return self._mock_extraction()
        
        prompt = f"""Analyze the following contract and extract these fields in JSON format:

{{
  "parties": ["list of party names"],
  "effective_date": "date in YYYY-MM-DD format or null",
  "term": "contract duration or null",
  "governing_law": "jurisdiction or null",
  "payment_terms": "payment terms description or null",
  "termination": "termination conditions or null",
  "auto_renewal": "yes/no/unclear",
  "confidentiality": "yes/no/unclear",
  "indemnity": "description or null",
  "liability_cap": {{
    "amount": number or null,
    "currency": "USD/EUR/etc or null"
  }},
  "signatories": [
    {{"name": "string", "title": "string"}}
  ]
}}

Contract Text:
{text_content[:8000]}

Return ONLY valid JSON, no additional text.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a legal contract analysis expert. Extract information accurately and return valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            content = response.choices[0].message.content.strip()
            
            # Clean up response if it contains markdown
            if content.startswith("```json"):
                content = content.split("```json")[1].split("```")[0].strip()
            elif content.startswith("```"):
                content = content.split("```")[1].split("```")[0].strip()
            
            extracted_data = json.loads(content)
            return extracted_data
            
        except Exception as e:
            logger.error(f"Error in OpenAI extraction: {str(e)}")
            return self._mock_extraction()
    
    def _mock_extraction(self) -> Dict:
        """Mock extraction for testing without API key"""
        return {
            "parties": ["Party A", "Party B"],
            "effective_date": "2024-01-01",
            "term": "12 months",
            "governing_law": "State of Delaware",
            "payment_terms": "Net 30 days",
            "termination": "30 days written notice",
            "auto_renewal": "yes",
            "confidentiality": "yes",
            "indemnity": "Standard indemnification clause",
            "liability_cap": {
                "amount": 100000,
                "currency": "USD"
            },
            "signatories": [
                {"name": "John Doe", "title": "CEO"},
                {"name": "Jane Smith", "title": "CFO"}
            ]
        }
    
    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for text chunks"""
        
        if not self.client:
            # Return mock embeddings (1536 dimensions for text-embedding-ada-002)
            return [[0.1] * 1536 for _ in texts]
        
        try:
            response = self.client.embeddings.create(
                model="text-embedding-ada-002",
                input=texts
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            return [[0.1] * 1536 for _ in texts]
    
    def answer_question(self, question: str, context: str) -> Dict:
        """Answer question based on context"""
        
        if not self.client:
            return {
                "answer": f"Mock answer for: {question}",
                "confidence": 0.85
            }
        
        prompt = f"""Based on the following contract context, answer the question accurately.
If the answer is not in the context, say "I cannot find this information in the provided contract."

Context:
{context}

Question: {question}

Provide a clear, concise answer with specific references to the contract sections.
"""
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful contract analysis assistant. Answer questions based only on the provided context."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=500
            )
            
            answer = response.choices[0].message.content.strip()
            
            return {
                "answer": answer,
                "confidence": 0.9
            }
            
        except Exception as e:
            logger.error(f"Error answering question: {str(e)}")
            return {
                "answer": f"Error processing question: {str(e)}",
                "confidence": 0.0
            }