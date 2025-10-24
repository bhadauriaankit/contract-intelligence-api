System: You are a legal contract analysis expert. Extract information accurately and return valid JSON only.

User: Analyze the following contract and extract these fields in JSON format:

{
  "parties": ["list of party names"],
  "effective_date": "date in YYYY-MM-DD format or null",
  "term": "contract duration or null",
  "governing_law": "jurisdiction or null",
  "payment_terms": "payment terms description or null",
  "termination": "termination conditions or null",
  "auto_renewal": "yes/no/unclear",
  "confidentiality": "yes/no/unclear",
  "indemnity": "description or null",
  "liability_cap": {
    "amount": number or null,
    "currency": "USD/EUR/etc or null"
  },
  "signatories": [
    {"name": "string", "title": "string"}
  ]
}
