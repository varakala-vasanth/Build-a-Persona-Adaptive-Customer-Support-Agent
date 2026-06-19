# 🤖 Persona-Adaptive Customer Support Agent

> An intelligent AI-powered support agent that detects customer personas, retrieves relevant knowledge base articles, generates tailored responses, and escalates to human agents when needed.

[![Python](https://img.shields.io/badge/Python-3.11+-blue)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30+-red)](https://streamlit.io)
[![Gemini](https://img.shields.io/badge/Google-Gemini%202.5-orange)](https://ai.google.dev)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20DB-green)](https://trychroma.com)

---

## 📋 Project Overview

This system automatically identifies the type of customer interacting with it (Technical Expert, Frustrated User, or Business Executive), retrieves relevant knowledge base documents using a RAG pipeline, generates responses in the appropriate tone, and escalates to a human support representative with a structured handoff JSON when necessary.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Streamlit Web UI                            │
│  User Message Input → Chat History → Persona Badge → Sources Panel  │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Persona Classifier (Gemini)                      │
│  Input: Raw message → Output: {persona, confidence, reasoning}      │
│  Classes: Technical Expert | Frustrated User | Business Executive   │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       RAG Pipeline                                  │
│  Query Embedding (text-embedding-004)                               │
│        ↓                                                            │
│  ChromaDB Cosine Similarity Search → Top-K Chunks                  │
│  Metadata: {source, chunk_index, score}                             │
└────────────────────────────┬────────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    Escalation Check                                 │
│  ┌─────────────────────┐    ┌──────────────────────────────────┐   │
│  │  Score < 0.40       │    │  Sensitive keyword detected      │   │
│  │  (low confidence)   │ OR │  (refund/legal/billing dispute)  │   │
│  └─────────────────────┘    └──────────────────────────────────┘   │
│  ┌─────────────────────────────────────────┐                       │
│  │  3+ consecutive Frustrated User turns   │                       │
│  └─────────────────────────────────────────┘                       │
└──────────┬─────────────────────────────────┬───────────────────────┘
           │ No escalation                   │ Escalate
           ▼                                 ▼
┌──────────────────────┐         ┌────────────────────────────────┐
│ Adaptive Response    │         │  Human Handoff JSON            │
│ Generator (Gemini)   │         │  {persona, issue, sources,     │
│ Persona-toned system │         │   confidence, recommended_     │
│ prompt + context     │         │   next_steps, priority}        │
└──────────────────────┘         └────────────────────────────────┘
```

---

## 🧠 Persona Detection Strategy

### Classification Method
The classifier uses **Google Gemini 2.5 Flash** with **structured JSON output** (response schema enforcement). The model is given a detailed system prompt describing each persona's linguistic characteristics and asked to return a strictly typed JSON payload.

### Prompt Design
The system instruction describes three personas with explicit markers:
- **Technical Expert**: Jargon, acronyms, API/config terminology, expects precision
- **Frustrated User**: Emotional language, urgency, repetition, dissatisfaction signals
- **Business Executive**: Outcome-focused, brevity preference, timeline interest, no jargon

### Output Schema
```json
{
  "persona": "Technical Expert | Frustrated User | Business Executive",
  "confidence": 0.0–1.0,
  "reasoning": "Brief explanation of classification decision"
}
```

Temperature is set to **0.1** for near-deterministic, reproducible classifications.

---

## 🔍 RAG Pipeline Design

### Chunking Strategy
- **Algorithm**: `RecursiveCharacterTextSplitter` — splits by `\n\n`, then `\n`, then space, then characters
- **Chunk Size**: 500 characters — focused enough for a single topic, large enough for complete thoughts
- **Chunk Overlap**: 50 characters — prevents key context (like API endpoints or steps) from being cut at boundaries

### Embedding Model
- **Model**: `text-embedding-004` (Google Gemini)
- **Dimensions**: 768-dimensional dense vectors
- Semantically similar texts (e.g., "password reset" and "account recovery") produce nearby vectors

### Vector Database
- **Database**: ChromaDB with `PersistentClient` — persists to `./chroma_db/`
- **Distance Metric**: Cosine similarity (`hnsw:space: cosine`)
- **Score Conversion**: `score = 1.0 - (distance / 2.0)` maps to [0, 1] range
- Idempotent ingestion: existing chunks are skipped on re-run

### Retrieval Strategy
- Query is embedded with the same `text-embedding-004` model
- Top-K nearest neighbors returned (default K=3, configurable via sidebar)
- Results sorted by score descending
- Each result includes: `{text, source, chunk_index, score}`

---

## ⚠️ Escalation Logic

### Triggers (evaluated in priority order)
1. **Sensitive Keywords** (highest priority): Message contains terms like `refund`, `chargeback`, `legal`, `fraud`, `billing dispute`, `delete account`, etc.
2. **Low Retrieval Confidence**: Best retrieval score < threshold (default 0.40)
3. **Repeated Frustration**: 3+ consecutive conversation turns classified as "Frustrated User"

### Configurable Thresholds
All thresholds are defined in [`src/config.py`](src/config.py) and can be adjusted from the Streamlit sidebar at runtime:
```python
CONFIDENCE_THRESHOLD = 0.40   # Minimum acceptable retrieval score
FRUSTRATION_TURN_LIMIT = 3    # Turns before frustration escalation
SENSITIVE_KEYWORDS = [...]    # Full list of escalation trigger words
```

### Handoff JSON Structure
```json
{
  "escalation_metadata": {
    "trigger": "sensitive_keyword | low_confidence | repeated_frustration",
    "reason": "Human-readable explanation",
    "timestamp": "2025-01-15T10:30:00+00:00",
    "retrieval_confidence": 0.28,
    "confidence_threshold": 0.40
  },
  "customer_profile": {
    "detected_persona": "Frustrated User",
    "issue_summary": "First 200 chars of the customer's message..."
  },
  "knowledge_base_context": {
    "sources_retrieved": ["billing_policy.txt", "faq_general.md"],
    "chunks_found": 3,
    "top_retrieval_score": 0.28
  },
  "conversation_history": [...],
  "attempted_steps": ["Automated RAG-based response attempted"],
  "recommended_next_steps": "Review billing records...",
  "priority": "HIGH | MEDIUM-HIGH | MEDIUM"
}
```

---

## 💻 Tech Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.11+ |
| LLM | Google Gemini 2.5 Flash | Latest |
| Embeddings | Gemini text-embedding-004 | Latest |
| Vector DB | ChromaDB | ≥0.4.0 |
| UI | Streamlit | ≥1.30.0 |
| Doc Chunking | LangChain RecursiveTextSplitter | ≥0.1.0 |
| PDF Parsing | pypdf | ≥3.0.0 |
| PDF Generation | fpdf2 | ≥2.7.0 |
| Env Variables | python-dotenv | ≥1.0.0 |

---

## 🚀 Setup Instructions

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/persona-support-agent.git
cd persona-support-agent
```

### 2. Create Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate        # macOS/Linux
# venv\Scripts\activate         # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
```bash
cp .env.example .env
```
Edit `.env` and add your Gemini API key:
```
GEMINI_API_KEY="your_actual_gemini_api_key_here"
```
Get a free API key at: https://aistudio.google.com/app/apikey

### 5. Generate the PDF Document
```bash
python generate_pdf.py
```
This creates `data/password_reset_guide.pdf`.

### 6. Ingest Knowledge Base Documents
```bash
python ingest.py
```
This processes all 10 documents in `data/` and indexes them into ChromaDB.

Expected output:
```
✅ api_troubleshooting.md         42
✅ billing_policy.txt             38
✅ password_reset_guide.pdf       35
...
TOTAL NEW CHUNKS                 320
```

### 7. Launch the App
```bash
streamlit run app.py
```
Open your browser to `http://localhost:8501`

---

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GEMINI_API_KEY` | ✅ Yes | Google Gemini API key from AI Studio |

---

## 📁 Project Structure

```
persona-support-agent/
│
├── data/                           ← Knowledge base documents (10 files)
│   ├── api_troubleshooting.md
│   ├── billing_policy.txt
│   ├── password_reset_guide.pdf    ← Generated by generate_pdf.py
│   ├── account_management.md
│   ├── onboarding_guide.txt
│   ├── sla_and_uptime.md
│   ├── integration_guide.md
│   ├── security_compliance.txt
│   ├── faq_general.md
│   └── troubleshooting_common.txt
│
├── src/
│   ├── __init__.py
│   ├── config.py                   ← All tunable thresholds & constants
│   ├── classifier.py               ← Gemini persona classifier (JSON output)
│   ├── rag_pipeline.py             ← Document ingestion & ChromaDB retrieval
│   ├── generator.py                ← Adaptive prompt compiler & LLM caller
│   └── escalator.py                ← Escalation triggers & handoff generator
│
├── app.py                          ← Streamlit Web UI
├── ingest.py                       ← One-time ingestion script
├── generate_pdf.py                 ← Generates password_reset_guide.pdf
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🧪 Example Queries

| # | Query | Expected Persona | Expected Behavior |
|---|-------|-----------------|-------------------|
| 1 | *"Where is the guide to clear cookies? It's been an hour and nothing is loading!"* | Frustrated User | Empathetic response, simple numbered steps |
| 2 | *"What are the header parameter requirements for bearer token auth implementation?"* | Technical Expert | Code blocks, HTTP headers, OAuth details |
| 3 | *"Our operational uptime is decreasing. When are billing disputes resolved?"* | Business Executive | Concise, timeline-focused, no jargon |
| 4 | *"I'm experiencing a database integration issue causing internal 500 errors."* | Technical Expert | Step-by-step diagnostics, error code analysis |
| 5 | *"My billing has duplicate charges. I demand an immediate refund!"* | Frustrated User | **Escalation triggered** → structured handoff JSON |

---

## ⚠️ Known Limitations

1. **PDF Extraction Quality**: Complex multi-column or scanned PDFs may produce garbled text. Simple text-based PDFs work best.
2. **No Persistent Memory**: Conversation history is stored in Streamlit session state and resets on page refresh.
3. **Gemini API Costs**: Each query makes 2 API calls (classify + generate) plus embedding calls. Monitor usage in AI Studio.
4. **Keyword-Based Sensitive Detection**: Sensitive keyword matching is literal; a phrase like "legal document" would trigger escalation even in benign contexts.
5. **English Only**: The current prompts and knowledge base are English-only.
6. **ChromaDB Local Storage**: The vector store is local to the machine running the app; not suitable for multi-instance deployment without a shared DB.

### Future Improvements
- Add conversation memory with Redis/PostgreSQL persistence
- Implement sentiment scoring for more nuanced frustration detection
- Support multilingual document ingestion
- Add a feedback rating system per response
- Integrate LangGraph for more complex agentic workflows
- Analytics dashboard with response quality metrics
