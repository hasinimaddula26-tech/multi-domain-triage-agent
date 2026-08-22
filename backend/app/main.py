import uuid
import datetime
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import subprocess

from backend.app.agents.intent_agent import IntentAgent
from backend.app.agents.context_agent import ContextAgent
from backend.app.agents.retrieval_agent import RetrievalAgent
from backend.app.agents.decision_agent import DecisionAgent
from backend.app.agents.response_agent import ResponseAgent
from backend.app.mock_db import get_transaction, get_customer

app = FastAPI(title="Commerce Intelligence Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Agents
data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../data/commerce"))
intent_agent = IntentAgent()
context_agent = ContextAgent()
retrieval_agent = RetrievalAgent(data_dir=data_dir)
decision_agent = DecisionAgent()
response_agent = ResponseAgent()

# Audit Log Storage (In-memory for prototype)
AUDIT_LOGS = []

class TriageRequest(BaseModel):
    query: str

class EscalationRequest(BaseModel):
    request_id: str
    reason: str

@app.post("/api/triage")
def triage_request(req: TriageRequest):
    request_id = f"req_{uuid.uuid4().hex[:8]}"
    timestamp = datetime.datetime.utcnow().isoformat()
    
    # 1. Intent Understanding
    intent, matched_kws, intent_conf = intent_agent.classify(req.query)
    
    # 2. Context & Tools
    context = context_agent.extract_and_enrich(req.query)
    
    # 3. Knowledge Retrieval
    retrieved_docs, retrieval_score = retrieval_agent.retrieve(req.query)
    
    # 4. Decision & Guardrails
    decision = decision_agent.evaluate(intent, intent_conf, context, retrieval_score, req.query)
    
    # 5. Response
    response = response_agent.generate(decision, retrieved_docs, context)
    
    # Audit Logging
    audit_entry = {
        "request_id": request_id,
        "timestamp": timestamp,
        "query": req.query,
        "intent": intent,
        "intent_confidence": intent_conf,
        "matched_keywords": matched_kws,
        "context": context,
        "retrieval_score": round(retrieval_score, 2),
        "retrieved_docs": retrieved_docs,
        "decision": decision,
        "final_response": response,
        "escalation_status": "ESCALATED" if decision["action"] == "ESCALATE" else "RESOLVED"
    }
    AUDIT_LOGS.append(audit_entry)
    
    return audit_entry

@app.get("/api/transactions/{transaction_id}")
def api_get_transaction(transaction_id: str):
    txn = get_transaction(transaction_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return txn

@app.get("/api/customer/{customer_id}")
def api_get_customer(customer_id: str):
    cust = get_customer(customer_id)
    if not cust:
        raise HTTPException(status_code=404, detail="Customer not found")
    return cust

@app.post("/api/tools/refund-status")
def api_refund_status(txn_id: str):
    txn = get_transaction(txn_id)
    if not txn:
        return {"status": "NOT_FOUND"}
    return {"refund_status": txn.get("refund_status", "UNKNOWN")}

@app.post("/api/escalations")
def api_escalate(req: EscalationRequest):
    return {"status": "success", "message": f"Request {req.request_id} escalated manually. Reason: {req.reason}"}

@app.get("/api/audit")
def get_audit_logs():
    return list(reversed(AUDIT_LOGS))

@app.get("/api/audit/{request_id}")
def get_audit_log(request_id: str):
    for log in AUDIT_LOGS:
        if log["request_id"] == request_id:
            return log
    raise HTTPException(status_code=404, detail="Audit log not found")

@app.post("/api/evaluate")
def run_evaluation():
    # Run the evaluation script
    eval_script = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../backend/evaluate.py"))
    # In Windows environment from PowerShell or via python
    try:
        env = os.environ.copy()
        env["PYTHONPATH"] = "."
        subprocess.run(["python", eval_script], env=env, check=True)
        return {"status": "success", "message": "Evaluation completed."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    
@app.get("/api/metrics")
def get_metrics():
    metrics_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../metrics.json"))
    if os.path.exists(metrics_file):
        with open(metrics_file, "r") as f:
            return json.load(f)
    return {"message": "Metrics not generated yet. Call /api/evaluate"}
