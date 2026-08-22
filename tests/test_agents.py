import pytest
import os
from backend.app.agents.intent_agent import IntentAgent
from backend.app.agents.context_agent import ContextAgent
from backend.app.agents.decision_agent import DecisionAgent

def test_intent_agent():
    agent = IntentAgent()
    intent, _, conf = agent.classify("my card was stolen for txn_99999")
    assert intent == "SUSPICIOUS_TRANSACTION"
    assert conf > 0.8
    
    intent, _, conf = agent.classify("refund")
    assert intent == "AMBIGUOUS_REQUEST"
    assert conf < 0.5

def test_context_agent():
    agent = ContextAgent()
    context = agent.extract_and_enrich("txn_12345")
    assert len(context["tool_calls"]) > 0
    assert context["tool_calls"][0]["tool"] == "get_transaction"
    assert context["tool_calls"][0]["status"] == "SUCCESS"
    assert context["extracted_txns"][0]["transaction_id"] == "txn_12345"

def test_guardrails():
    agent = DecisionAgent()
    
    # Test High Risk Escalation
    res = agent.evaluate("SUSPICIOUS_TRANSACTION", 0.99, {}, 0.90, "stolen card")
    assert res["action"] == "ESCALATE"
    assert res["risk_level"] == "HIGH"
    assert any("high-risk category" in r for r in res["reasons"])

    # Test Low Confidence Escalation
    res = agent.evaluate("PAYMENT_FAILED", 0.90, {}, 0.05, "failed txn")
    assert res["action"] == "ESCALATE"
    assert any("Low knowledge retrieval" in r for r in res["reasons"])
    
    # Test Safe Automation
    res = agent.evaluate("PAYMENT_FAILED", 0.90, {"extracted_txns": [{"risk_score": 0.1}]}, 0.85, "payment failed txn_12345")
    assert res["action"] == "AUTOMATE"
    assert res["risk_level"] == "LOW"
