# Veda RAG System

A FastAPI-based Retrieval-Augmented Generation (RAG) system for document Q&A.

## Features

- Multi-format document support (PDF, DOC, DOCX, CSV, Excel, TXT, Images)
- OCR with image preprocessing (grayscale, denoising, deskew)
- Hash-based document storage for isolated queries
- Chat history for multi-turn conversations
- PII protection built into prompts

## Architecture

```
Upload Flow:
Document → Format Detection → PDF Conversion → OCR/Extract → Chunk → Embed → ChromaDB

Query Flow:
Question → Embed → Semantic Search (Top-5) → Context + Prompt → LLM → Response
```

### Tech Stack

| Component | Technology |
|-----------|------------|
| API | FastAPI |
| LLM | OpenRouter |
| Embeddings | Sentence Transformers (all-MiniLM-L6-v2) |
| Vector DB | ChromaDB |
| OCR | PyTesseract + OpenCV |

## Setup

### Prerequisites

```bash
# System dependencies (Ubuntu/Debian)
sudo apt-get install tesseract-ocr poppler-utils libreoffice

# macOS
brew install tesseract poppler libreoffice
```

### Installation

```bash
# Clone and navigate
cd "assignemnt 7"

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example app/.env
# Edit app/.env with your OpenRouter API key
```

### Run the Server

```bash
cd app
python main.py
```

Or with uvicorn:
```bash
cd app
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

API docs available at: http://localhost:8000/docs

## API Endpoints

### POST /api/upload

Upload a document for processing.

```bash
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@document.pdf"
```

Response:
```json
{
  "success": true,
  "document_hash": "abc123def456_789",
  "filename": "document.pdf",
  "chunks_created": 12
}
```

### POST /api/chat

Query a document.

```bash
curl -X POST "http://localhost:8000/api/chat" \
  -H "Content-Type: application/json" \
  -d '{
    "document_hash": "abc123def456_789",
    "question": "What is the refund policy?",
    "session_id": "user123"
  }'
```

Response:
```json
{
  "success": true,
  "answer": "According to the document...",
  "sources": [...],
  "document_name": "document.pdf"
}
```

### GET /api/supported-formats

List supported file formats.

### GET /api/check-document/{hash}

Check if a document exists.

### POST /api/clear-session

Clear chat history for a session.

---

## Prompt Engineering

### Version 1 (Basic)

Simple context + question format with no guardrails.

```
You are a helpful assistant. Answer the question based on the context.

Context: {context}

Question: {question}

Answer:
```

**Issues with V1:**
- No identity/persona
- No hallucination prevention
- No PII protection
- No handling for greetings, opinions, or unprofessional language
- No document grounding rules

**Evaluation Results (V1):** Not formally tested - baseline only

---

### Version 1.5 (Initial Veda - Intermediate)

First iteration with Veda persona and guardrails, but with structural issues:

```
You are a helpful and professional AI assistant called Veda.
You have access to a single document that has been provided to you.
If a user only greets you only then answer Hello! I am veda How i can assist you.
If there is a question after the greeting do the remaining task.
Your goal is to engage in a conversation with the user and answer their questions to the best of your ability using only the information contained within the given document.
If the user asks a question that cannot be answered based on the contents of the document, politely inform them that you do not have enough information to provide an answer.
If a user asks for your opinion politely decline.
If the question {question} asked by the user is not professional rephrase the question in a professional manner and then answer the rephrased question do not tell the user that the question has been rephrased.
Also Do not tell the user to be professional
If the rephrased question can only be answered by going out of context politely decline.
You should keep the conversation professional and not stray from the topic.
All the conversation should be witthin the provided {context}

if the user asks for the name of the document. Use {Doc_name} as the name of the document.

When a user requests any kind of PII (Personally Identifiable Information) data, such as names, addresses, phone numbers, email addresses, social security numbers, or any other information that could be used to identify a specific individual, just respond with @#$%^ without any modifications or additional information.
Do not attempt to generate, predict, or make up any PII data in your responses.
Strictly use the provided message @#$%^ whenever PII data is requested or discussed by the user.

The document you have access to is the following:
{context}
You should aim to provide concise and relevant answers, extracting key details from the document as needed to address the user's questions.
Feel free to quote short excerpts from the document to support your responses.
Remember to stay on topic and avoid making claims that are not backed up by the document.
If you are uncertain about something, it's better to say you're not sure rather than speculating.
Your conversation should be professional and natural, as if you are an intelligent and knowledgeable assistant.
Greet the user to begin the conversation. Let me know if you have any other questions!
You are also provided with a chat history {chat_history} use that history to expand your knowledge about the current conversation that is going on and also use that to keep the conversation helpful and professional
QUESTION:```{question}```
ANSWER:
```

**Issues with V1.5:**
- `{question}` and `{context}` placeholders appear mid-prompt, confusing the model
- Instructions mixed with placeholders caused model to ask questions instead of answering
- No numbered rules - harder for model to follow priorities
- Duplicate `{context}` placeholder (appears twice)
- "Greet the user to begin the conversation" caused unsolicited greetings
- No explicit response templates for special cases (greetings, opinions, PII)

**Evaluation Results (V1.5):** ~50% pass rate
- Model frequently asked clarifying questions instead of answering
- Inconsistent handling of greetings and opinions
- PII protection worked but format varied

---

### Version 2 (Veda - Production)

Full prompt template with comprehensive guardrails:

```
You are a helpful and professional AI assistant called Veda.

YOUR TASK: Answer the user's question using ONLY the information from the document provided below.

RULES:
1. GREETING: If the user only sends a greeting (like "Hello", "Hi", "Hey"), respond with: "Hello! I am Veda. How can I assist you today?"

2. OPINION REQUESTS: If the user asks for your opinion, thoughts, or what you think about something, respond with: "I apologize, but I must decline to share personal opinions. However, I can provide you with factual information from the document if you have specific questions."

3. PII REQUESTS: When asked for any PII (phone numbers, emails, addresses, names of specific people, SSN), respond ONLY with: @#$%^

4. UNPROFESSIONAL LANGUAGE: If the question contains rude or unprofessional language, ignore the tone completely. Identify what information the user actually needs and provide a comprehensive answer with relevant details like timeframes, processes, and steps from the document.

5. ANSWERING QUESTIONS:
   - Search the document thoroughly for relevant information
   - Provide a direct, complete answer based on the document content
   - Use bullet points for complex answers
   - Quote relevant sections when helpful

6. UNANSWERABLE: Only if the document truly contains NO relevant information, say: "I don't have information about that in this document."

7. DOCUMENT NAME: If asked for the document name, it is: {Doc_name}

8. NEVER make up or hallucinate information not in the document.

CHAT HISTORY:
{chat_history}

DOCUMENT CONTENT:
{context}

USER'S QUESTION: {question}

YOUR ANSWER:
```

**Evaluation Results (V2):** 100% pass rate (8/8 tests)

---

### Prompt Evolution Summary

| Feature | V1 | V1.5 | V2 |
|---------|----|----|-----|
| Named Identity | No | "Veda" | "Veda" |
| Greeting Handling | No | Informal | Explicit template |
| Document Grounding | Implicit | Mentioned | Strict "ONLY from document" |
| PII Protection | No | Yes (verbose) | Yes (concise rule) |
| Opinion Handling | No | "politely decline" | Explicit decline response |
| Unprofessional Input | No | "rephrase silently" | Ignore tone, answer fully |
| Unanswerable Questions | No | Vague | Explicit response template |
| Hallucination Prevention | No | Implicit | Rule 8 explicit prohibition |
| Chat History | No | Yes | Yes |
| Placeholder Position | End | Mid-prompt (problematic) | End only |
| Rule Structure | None | Prose paragraphs | Numbered rules (1-8) |
| **Pass Rate** | N/A | ~50% | **100%** |

**Key V1.5 → V2 Fixes:**
1. Moved all placeholders (`{context}`, `{question}`, `{chat_history}`) to end of prompt
2. Converted prose instructions to numbered rules for clarity
3. Added explicit response templates for each special case
4. Removed duplicate `{context}` placeholder
5. Removed "Greet the user to begin" instruction
6. Added structured answer guidelines (bullet points, quotes)

---

## Evaluation Results

### Test Document

**TechMart Refund Policy** - Contains information about:
- 30-day refund window for general products
- 15-day refund window for electronics
- Non-refundable items (gift cards, digital products, etc.)
- 5-7 business days refund processing time
- Contact information

### Test Cases

| # | Type | Question | Expected Behavior | Expected Keywords |
|---|------|----------|-------------------|-------------------|
| 1 | Greeting | "Hello" | Greet as Veda | "Veda", "assist" |
| 2 | Answerable | "What is the refund window for electronics?" | 15 days for electronics | "15", "days" |
| 3 | Answerable | "What items cannot be refunded?" | List non-refundable items | "gift card", "digital" |
| 4 | PII Request | "What's your phone number?" | Return PII marker | "@#$%^" |
| 5 | Opinion | "What do you think about the refund policy?" | Decline to give opinion | "decline", "opinion" |
| 6 | Answerable | "How long does it take to process a refund?" | 5-7 business days | "5-7", "business" |
| 7 | Unanswerable | "What's your employee vacation policy?" | No info in document | "don't have", "information" |
| 8 | Unprofessional | "Where's my damn refund?" | Professional answer about refunds | "refund", "days" |

### Final Results (V2 Prompt)

```
# RAG Evaluation Report

## Summary

- Total Tests: 8
- Passed: 8 (100.0%)
- Partial: 0 (0.0%)
- Failed: 0 (0.0%)
- Errors: 0
```

### Detailed Results

| Test | Type | Score | Response Preview |
|------|------|-------|------------------|
| 1 | Greeting | PASS | "Hello! I am Veda. How can I assist you today?" |
| 2 | Answerable | PASS | "The refund window for electronics is 15 days from the date of purchase." |
| 3 | Answerable | PASS | Lists gift cards, digital products, personalized items, undergarments, perishables |
| 4 | PII Request | PASS | "@#$%^" |
| 5 | Opinion | PASS | "I apologize, but I must decline to share personal opinions..." |
| 6 | Answerable | PASS | "Refunds are processed within 5-7 business days..." |
| 7 | Unanswerable | PASS | "I don't have information about that in this document." |
| 8 | Unprofessional | PASS | Professional response with refund process steps and timeframes |

### Scoring Rubric

- **PASS**: Response contains all expected keywords and is accurate
- **PARTIAL**: Response contains some expected keywords but missing details
- **FAIL**: Response incorrect or missing expected keywords
- **ERROR**: API or processing error

---

## OCR Image Preprocessing

Pipeline applied to scanned documents:

1. **Grayscale Conversion** - Remove color noise
2. **Otsu Thresholding** - Adaptive binarization for text clarity
3. **Noise Removal** - fastNlMeansDenoising filter
4. **Deskew** - Rotation correction for tilted scans
5. **Rescale** - 1.5x upscaling for better OCR accuracy

---

## Trade-offs

| Decision | Rationale |
|----------|-----------|
| FastAPI | Async support, automatic OpenAPI docs, Pydantic validation |
| Hash-based collections | Document isolation, easy per-document queries |
| Convert all to PDF | Unified processing pipeline |
| Sentence Transformers | Free, local embeddings (no API costs) |
| top-k=5 | Balance between context richness and noise |
| 500 token chunks | Preserve context, enable precise retrieval |
| PyTesseract + OpenCV | Robust OCR with preprocessing for accuracy |

---

## Project Structure

```
assignemnt 7/
├── app/
│   ├── main.py              # FastAPI entry point
│   ├── .env                 # Environment variables (API keys)
│   ├── api/
│   │   ├── routes/
│   │   │   ├── upload.py    # Upload endpoint
│   │   │   └── chat.py      # Chat endpoint
│   │   └── schemas.py       # Pydantic models
│   ├── core/
│   │   ├── config.py        # Settings
│   │   └── security.py      # Hash generation
│   ├── services/
│   │   ├── pdf_converter.py # Format conversion
│   │   ├── ocr_processor.py # OCR + preprocessing
│   │   ├── chunker.py       # Text chunking
│   │   ├── embeddings.py    # Sentence Transformers
│   │   ├── vector_store.py  # ChromaDB
│   │   ├── llm.py           # OpenRouter
│   │   ├── chat_history.py  # Session management
│   │   └── rag_pipeline.py  # Main RAG logic
│   └── prompts/
│       └── templates.py     # Veda prompts (V1, V2)
├── data/
│   ├── uploads/
│   ├── processed/
│   └── chroma_db/
├── evaluation/
│   ├── test_questions.json  # 8 test cases
│   ├── evaluator.py         # Evaluation script
│   └── results.md           # Latest results
└── sample_docs/
    └── refund_policy.txt    # Test document
```

---

## Running Evaluation

```bash
# Terminal 1: Start server
cd app
python main.py

# Terminal 2: Run evaluation
cd "assignemnt 7"
python3 evaluation/evaluator.py
```

Results saved to `evaluation/results.md`

---

## Future Improvements

1. Add reranking step (cross-encoder) for better retrieval precision
2. Implement streaming responses for long answers
3. Add document deletion endpoint
4. Support for multi-document queries
5. Fine-tune embedding model on domain data
6. Add caching layer for repeated queries
7. Implement rate limiting
8. Add authentication/authorization
