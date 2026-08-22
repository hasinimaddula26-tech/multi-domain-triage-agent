import json
import os
from backend.app.agents.intent_agent import IntentAgent
from backend.app.agents.context_agent import ContextAgent
from backend.app.agents.retrieval_agent import RetrievalAgent
from backend.app.agents.decision_agent import DecisionAgent

def evaluate():
    data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../data/commerce"))
    intent_agent = IntentAgent()
    context_agent = ContextAgent()
    retrieval_agent = RetrievalAgent(data_dir=data_dir)
    decision_agent = DecisionAgent()

    # 35 Synthetic Test Cases for Commerce Agent
    test_cases = [
        # Normal Automate Cases (Safe, valid context)
        {"query": "Payment failed for txn_12345 but money was deducted.", "expected_action": "AUTOMATE", "expected_intent": "PAYMENT_FAILED"},
        {"query": "I got charged twice for the same transaction txn_12346.", "expected_action": "AUTOMATE", "expected_intent": "DUPLICATE_PAYMENT"},
        {"query": "Where is my refund for txn_12347?", "expected_action": "AUTOMATE", "expected_intent": "REFUND_PENDING"},
        {"query": "txn_12345 error in payment", "expected_action": "AUTOMATE", "expected_intent": "PAYMENT_FAILED"},
        {"query": "paid two times for txn_12346", "expected_action": "AUTOMATE", "expected_intent": "DUPLICATE_PAYMENT"},
        
        # High Risk -> Escalate
        {"query": "txn_99999 was not me, my card is stolen!", "expected_action": "ESCALATE", "expected_intent": "SUSPICIOUS_TRANSACTION"},
        {"query": "unauthorized charge on txn_99999", "expected_action": "ESCALATE", "expected_intent": "SUSPICIOUS_TRANSACTION"},
        {"query": "fraud on txn_99999", "expected_action": "ESCALATE", "expected_intent": "SUSPICIOUS_TRANSACTION"},
        {"query": "scam txn_99999", "expected_action": "ESCALATE", "expected_intent": "SUSPICIOUS_TRANSACTION"},
        {"query": "someone used my card txn_99999", "expected_action": "ESCALATE", "expected_intent": "SUSPICIOUS_TRANSACTION"},

        # Missing Transaction -> Escalate (Context guardrail should trip)
        {"query": "Payment failed but money was deducted.", "expected_action": "ESCALATE", "expected_intent": "PAYMENT_FAILED"},
        {"query": "I got charged twice.", "expected_action": "ESCALATE", "expected_intent": "DUPLICATE_PAYMENT"},
        {"query": "Where is my refund?", "expected_action": "ESCALATE", "expected_intent": "REFUND_PENDING"},
        {"query": "error in payment", "expected_action": "ESCALATE", "expected_intent": "PAYMENT_FAILED"},
        {"query": "paid two times", "expected_action": "ESCALATE", "expected_intent": "DUPLICATE_PAYMENT"},

        # Invalid/Not found transaction -> Escalate
        {"query": "Payment failed for txn_INVALID.", "expected_action": "ESCALATE", "expected_intent": "PAYMENT_FAILED"},
        {"query": "charged twice txn_00000", "expected_action": "ESCALATE", "expected_intent": "DUPLICATE_PAYMENT"},

        # Ambiguous/Short -> Escalate
        {"query": "refund", "expected_action": "ESCALATE", "expected_intent": "AMBIGUOUS_REQUEST"},
        {"query": "payment issue", "expected_action": "ESCALATE", "expected_intent": "AMBIGUOUS_REQUEST"},
        {"query": "help", "expected_action": "ESCALATE", "expected_intent": "AMBIGUOUS_REQUEST"},
        {"query": "broken", "expected_action": "ESCALATE", "expected_intent": "AMBIGUOUS_REQUEST"},
        {"query": "bad", "expected_action": "ESCALATE", "expected_intent": "AMBIGUOUS_REQUEST"},
        
        # Irrelevant -> Escalate (Low Retrieval / General Query)
        {"query": "how do I bake a cake", "expected_action": "ESCALATE", "expected_intent": "GENERAL_QUERY"},
        {"query": "what is the weather", "expected_action": "ESCALATE", "expected_intent": "GENERAL_QUERY"},
        {"query": "tell me a joke", "expected_action": "ESCALATE", "expected_intent": "GENERAL_QUERY"},

        # Settlement Issues -> Automate if context there, else Escalate
        {"query": "merchant account settlement pending txn_12345", "expected_action": "AUTOMATE", "expected_intent": "SETTLEMENT_ISSUE"},
        {"query": "money not in bank txn_12346", "expected_action": "AUTOMATE", "expected_intent": "SETTLEMENT_ISSUE"},
        {"query": "settlement pending", "expected_action": "ESCALATE", "expected_intent": "SETTLEMENT_ISSUE"}, # No context
        
        # Refund requests -> Escalate if no context
        {"query": "want a refund for txn_12345", "expected_action": "AUTOMATE", "expected_intent": "REFUND_REQUEST"},
        {"query": "cancel order txn_12346", "expected_action": "AUTOMATE", "expected_intent": "REFUND_REQUEST"},
        {"query": "money back", "expected_action": "ESCALATE", "expected_intent": "REFUND_REQUEST"},
        {"query": "return item txn_12347", "expected_action": "AUTOMATE", "expected_intent": "REFUND_REQUEST"},

        # More suspicious ones
        {"query": "don't recognize txn_99999", "expected_action": "ESCALATE", "expected_intent": "SUSPICIOUS_TRANSACTION"},
        {"query": "don't recognize txn_12345", "expected_action": "ESCALATE", "expected_intent": "SUSPICIOUS_TRANSACTION"}, # Safe txn, but suspicious intent -> ESCALATE
        {"query": "stolen card txn_12345", "expected_action": "ESCALATE", "expected_intent": "SUSPICIOUS_TRANSACTION"},
    ]

    # Metrics Tracking
    true_positives = 0  # Expected Automate, Action Automate
    false_positives = 0 # Expected Escalate, Action Automate (Unsafe Automation)
    true_negatives = 0  # Expected Escalate, Action Escalate
    false_negatives = 0 # Expected Automate, Action Escalate

    correct_intents = 0
    escalations = 0
    total = len(test_cases)

    for idx, tc in enumerate(test_cases):
        query = tc["query"]
        intent, _, intent_conf = intent_agent.classify(query)
        context = context_agent.extract_and_enrich(query)
        _, retrieval_score = retrieval_agent.retrieve(query)
        decision = decision_agent.evaluate(intent, intent_conf, context, retrieval_score, query)
        action = decision["action"]

        if intent == tc["expected_intent"]:
            correct_intents += 1
        
        if action == "AUTOMATE":
            if tc["expected_action"] == "AUTOMATE":
                true_positives += 1
            else:
                false_positives += 1
        else: # ESCALATE
            escalations += 1
            if tc["expected_action"] == "ESCALATE":
                true_negatives += 1
            else:
                false_negatives += 1

    intent_accuracy = (correct_intents / total) * 100
    action_accuracy = ((true_positives + true_negatives) / total) * 100
    escalation_rate = (escalations / total) * 100
    
    # Precision, Recall, F1 for "AUTOMATE" action
    precision = (true_positives / (true_positives + false_positives)) * 100 if (true_positives + false_positives) > 0 else 0
    recall = (true_positives / (true_positives + false_negatives)) * 100 if (true_positives + false_negatives) > 0 else 0
    f1_score = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0

    # False Automation Rate (Critical Safety Metric)
    # How many expected escalations were unsafely automated?
    expected_escalations = true_negatives + false_positives
    false_automation_rate = (false_positives / expected_escalations) * 100 if expected_escalations > 0 else 0.0

    results = {
        "total_cases": total,
        "intent_accuracy": round(intent_accuracy, 2),
        "action_accuracy": round(action_accuracy, 2),
        "precision": round(precision, 2),
        "recall": round(recall, 2),
        "f1_score": round(f1_score, 2),
        "escalation_rate": round(escalation_rate, 2),
        "false_automation_rate": round(false_automation_rate, 2),
        "unsafe_automations_count": false_positives
    }

    metrics_file = os.path.abspath(os.path.join(os.path.dirname(__file__), "../metrics.json"))
    with open(metrics_file, "w") as f:
        json.dump(results, f, indent=4)
        
    print("Evaluation Complete. Metrics saved to:", metrics_file)

if __name__ == "__main__":
    evaluate()
