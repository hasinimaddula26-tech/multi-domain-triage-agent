# IBM Bob Technology Usage Report

## Overview
This document outlines how **IBM Bob**, the AI-powered development partner, was utilized during the development of the **AgentGuard AI** (Agentic Customer Support & Commerce Intelligence Platform) project for the SkillUp Hackathon.

Given IBM Bob's capability to understand full repository context and assist across the Software Development Lifecycle (SDLC), it played a crucial role in accelerating our transition from a monolithic legacy script to a modern, multi-agent FastAPI platform.

## Key Areas of IBM Bob Utilization

### 1. Legacy Code Refactoring & Context Understanding
Our initial prototype was a single-file terminal script. We used IBM Bob's full-repository context capabilities to analyze the existing `classifier.py` and `decision_engine.py` files. Bob assisted in conceptually breaking down the monolith into specialized agents (`IntentAgent`, `ContextAgent`, `RetrievalAgent`, `DecisionAgent`, `ResponseAgent`) while ensuring we didn't lose the core keyword-matching and TF-IDF logic.

### 2. FastAPI Backend Generation
IBM Bob was instrumental in generating the boilerplate and routing logic for the FastAPI backend. By providing Bob with our desired Agentic workflow, it helped stub out the `/api/triage` endpoint, correctly mapping the Pydantic models for incoming requests and formatting the JSON audit trail output.

### 3. Frontend UI Development
We utilized IBM Bob to rapidly prototype the HTML/TailwindCSS frontend. By describing the need for a "Live Triage Dashboard with an Agentic Workflow visualization," Bob generated the complex grid layouts, the dynamic DOM manipulation scripts in Vanilla JS, and the color-coded "Decision & Guardrail" UI components. This saved hours of manual CSS tuning.

### 4. Synthetic Data & Mock Tools
To ensure the project remained safe and didn't use real financial data, we tasked Bob with generating a synthetic commerce database (`mock_db.py`). Bob created realistic edge-case transactions (e.g., duplicate payments, high-risk fraud scores, and pending refunds) which were essential for testing our guardrails.

### 5. Test Driven Development & Evaluation
IBM Bob assisted in writing the Pytest suite (`test_agents.py`) to verify our guardrails. Furthermore, it helped construct the 35-case synthetic evaluation framework (`evaluate.py`), writing the logic to calculate Precision, Recall, F1 Score, and the critical False Automation Rate metrics based on the expected vs. actual agent actions.

## Conclusion
IBM Bob acted as a true pair-programming agentic partner. Its ability to maintain the context of our entire workspace allowed us to build a robust, enterprise-inspired AI operations platform within the tight time constraints of the hackathon.
