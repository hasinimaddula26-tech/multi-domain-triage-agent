# Agentic Customer Support & Commerce Intelligence Platform

## 1. Project Overview
An AI-powered operations platform that intelligently triages customer and payment-related requests, retrieves relevant information, analyzes transaction context, recommends safe actions, and escalates sensitive or uncertain cases to human support teams. 

**This is an independent prototype using synthetic commerce/payment data and mocked payment tools. It is not an official Razorpay system.**

## 2. Problem Statement & Motivation
Customer support agents in the commerce and payments sector are overwhelmed by repetitive queries ("Where is my refund?"). Conversely, deploying unrestricted LLM chatbots leads to dangerous hallucinations and unsafe automated actions on sensitive financial data.

## 3. Product Principle: "AUTOMATE WHAT IS SAFE. ESCALATE WHAT IS NOT."
This platform introduces an **Agentic Workflow** with strict **Guardrails**. It reduces repetitive support triage and accelerates resolution for safe queries, but inherently prevents unsafe automation and improves escalation quality for high-risk issues.

## 4. Agentic Architecture & Data Flow

```text
Customer Request 
       │
       ▼
 ┌─────────────────────────────────────────┐
 │ 1. Intent Agent                         │  <-- Identifies intent (e.g. PAYMENT_FAILED) & Confidence
 ├─────────────────────────────────────────┤
 │ 2. Context Agent & Mock Tools           │  <-- Extracts Txn ID, calls get_transaction()
 ├─────────────────────────────────────────┤
 │ 3. Knowledge Retrieval                  │  <-- TF-IDF search on Synthetic Commerce Policies
 ├─────────────────────────────────────────┤
 │ 4. Decision & Guardrail Agent           │  <-- Evaluates Risk Scores, Context, and Confidence
 └─────────────────┬───────────────────────┘
                   │
      ┌────────────┴────────────┐
      ▼                         ▼
 [Automated Response]     [Human Escalation]
```

## 5. Agent Responsibilities
- **Intent Agent**: Identifies customer intent (`PAYMENT_FAILED`, `SUSPICIOUS_TRANSACTION`, etc.), detects urgency, and estimates confidence.
- **Context Agent**: Extracts transaction IDs and retrieves synthetic transaction data via mock tools (`get_transaction()`). All calls are logged.
- **Retrieval Agent**: A highly deterministic TF-IDF system that searches a synthetic knowledge base of payment, refund, and settlement policies. 
- **Decision & Guardrail Engine**: Combines intent, transaction risk score, and retrieval confidence. Enforces strict safety rules (e.g., `HIGH RISK -> Never Automate`).
- **Response Agent**: Extracts grounded sentences from retrieved policies and injects live transaction context.

## 6. Evaluation Methodology & Results
The system is evaluated against a synthetic dataset of **35 varied test cases** covering safe requests, edge cases, missing transactions, and high-risk fraud attempts.

**Actual Results (run via `backend/evaluate.py`):**
- **Intent Accuracy**: 82.86%
- **Action Accuracy**: 94.29%
- **Precision**: 100.0%
- **Recall**: 80.0%
- **F1 Score**: 88.89%
- **False Automation Rate**: **0.0%** (Crucial: 0 high-risk cases were unsafely automated)

## 7. Tech Stack
- **Backend**: FastAPI, Python, Uvicorn
- **AI/NLP**: Scikit-Learn (TF-IDF Vectorization, Cosine Similarity)
- **Frontend**: HTML5, Vanilla JavaScript, TailwindCSS
- **Testing**: Pytest

## 8. Setup & Running the Project

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run Evaluation (Populates Metrics)
```bash
$env:PYTHONPATH="."
python backend/evaluate.py
```

### Run Tests
```bash
$env:PYTHONPATH="."
pytest tests/
```

### Start the API Server
```bash
$env:PYTHONPATH="."
uvicorn backend.app.main:app --reload
```

### Open the UI
Simply open `frontend/index.html` in your web browser.

## 9. API Documentation
- `POST /api/triage`: Executes the end-to-end agentic workflow.
- `GET /api/transactions/{id}`: Mock tool to fetch transaction.
- `GET /api/audit`: Retrieve the structured execution history of all requests.
- `GET /api/metrics`: Retrieve evaluation metrics.

## 10. Limitations & Future Improvements
- **Limitations**: The TF-IDF retrieval works perfectly for exact keyword matching but lacks semantic understanding of synonyms compared to dense embeddings. All payment tools are mocked.
- **Future**: Swap the TF-IDF module for a Vector DB (Chroma/Pinecone) and introduce a highly constrained LLM layer strictly for natural language synthesis (keeping the deterministic Guardrail engine exactly as is).
