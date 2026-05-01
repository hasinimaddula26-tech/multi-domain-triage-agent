# Multi-Domain Support Triage Agent

## 🚀 Overview

A **terminal-based AI agent** designed for hackathons that triages support tickets across three ecosystems:
**HackerRank**, **Claude**, and **Visa**.

The system classifies each ticket, retrieves relevant documents from a local offline corpus using TF-IDF, and decides whether to **reply** (with a grounded, domain-specific answer) or **escalate** to a human agent based on multi-gate risk assessments.

---

## 🎯 Key Features

- **Fully Offline**: Zero external APIs or internet required.
- **Deterministic Pipeline**: Same input always produces the same structured output.
- **Elite Justification**: 4-part reasoning trace for every decision (Classification, Domain, Evidence count, Confidence banding).
- **Safe Escalation**: Multi-gate logic catches high-risk cases (fraud, security), short queries, and low-confidence retrievals.
- **Zero Hallucination**: Strict extractive response generation with domain-aware framing.
- **Intelligent Triage**: Multi-intent handling with risk-priority tie-breaking (Visa > HackerRank > Claude).

---

## 🛠 Architecture

```
Input CSV (subject + issue)
        │
        ▼
  utils.py            →  Text cleaning & structured logging
        │
        ▼
  classifier.py       →  request_type + product_area (keyword scoring + tie-breaking)
        │
        ▼
  retriever.py        →  TF-IDF cosine similarity (domain-restricted corpus)
        │
        ▼
  decision_engine.py  →  Risk triggers + confidence banding + short-query guard
        │
        ▼
  generator.py        →  Extractive response (Jaccard dedup + domain prefix)
        │
        ▼
  output.csv          →  status, product_area, response, justification, request_type
```

---

## 📁 Project Structure

```
project-root/
├── main.py                 ← Terminal entry point
├── code/
│   ├── agent.py            ← Pipeline orchestrator
│   ├── classifier.py       ← request_type & product_area classification
│   ├── retriever.py        ← TF-IDF retrieval (domain-restricted)
│   ├── decision_engine.py  ← Risk assessment + escalation logic
│   ├── generator.py        ← Extractive response generation
│   ├── utils.py            ← Logging, CSV I/O, text cleaning
│
├── data/                   ← Offline Support Corpus
│   ├── hackerrank/         
│   ├── claude/             
│   └── visa/               
│
└── support_tickets/
    ├── support_tickets.csv ← Input tickets
    └── output.csv          ← Generated output (auto-created)
```

---

## ⚙️ How to Run

### 1. Install dependencies

```bash
pip install pandas scikit-learn numpy
```

### 2. Execute the Pipeline

```bash
python code/main.py
```

### 3. Review Results

The output is written to `support_tickets/output.csv` following the strict submission schema:

| Column | Description |
|---|---|
| `status` | `replied` \| `escalated` |
| `product_area` | `hackerrank` \| `claude` \| `visa` \| `general` (fallback) |
| `response` | Concise extractive answer (≤3 sents) with domain-aware prefix |
| `justification` | Elite 4-part reasoning trace with confidence banding |
| `request_type` | `bug` \| `feature_request` \| `product_issue` \| `invalid` |

---

## 🧠 Core Logic & Safety Gates

### Escalation Hierarchy
A ticket is escalated if **any** of the following triggers:
1. **Gate 0 (Short Query)**: Query < 3 words (too ambiguous).
2. **Gate 1 (Invalid)**: request_type is `invalid` (gibberish/empty).
3. **Gate 2 (General)**: Domain could not be identified confidently.
4. **Gate 3 (High Risk)**: Detected terms like `fraud`, `scam`, `stolen`, `billing dispute`, `hack`, `password`.
5. **Gate 4 (Low Confidence)**: TF-IDF score < 0.10 or all chunks < 40 characters.

### Multi-Intent Tie-Breaking
When keywords match multiple domains equally, the system uses a **risk-priority** order:
**Visa (Financial)** > **HackerRank** > **Claude**.

### Response Generation
- **Domain Framing**: Replies are prefixed with "According to [Domain] support documentation...".
- **Jaccard De-duplication**: Removes near-duplicate sentences from retrieved chunks.
- **Conciseness**: Capped at top 3 most relevant sentences.

---

## 🔍 Validation

Run the provided validation script to ensure schema compliance and sanity check justifications:
```bash
python validate.py
```
