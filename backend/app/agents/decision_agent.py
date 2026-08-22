class DecisionAgent:
    def __init__(self, retrieval_threshold=0.10, intent_threshold=0.50):
        self.retrieval_threshold = retrieval_threshold
        self.intent_threshold = intent_threshold

    def evaluate(self, intent: str, intent_confidence: float, context: dict, retrieval_score: float, query: str):
        escalate = False
        reasons = []
        risk_level = "LOW"
        
        # 1. Intent based risk
        if intent == "SUSPICIOUS_TRANSACTION":
            escalate = True
            risk_level = "HIGH"
            reasons.append("Intent matched high-risk category (SUSPICIOUS_TRANSACTION).")
            
        if intent == "AMBIGUOUS_REQUEST":
            escalate = True
            reasons.append("Query intent is ambiguous.")
            
        # 2. Intent Confidence
        if intent_confidence < self.intent_threshold:
            escalate = True
            reasons.append(f"Intent confidence ({intent_confidence}) below threshold ({self.intent_threshold}).")

        # 3. Transaction based risk & context checks
        txns = context.get("extracted_txns", [])
        if not txns and intent not in ["GENERAL_QUERY", "AMBIGUOUS_REQUEST"]:
            escalate = True
            reasons.append("No valid transaction ID found in query, but intent usually requires one.")
            
        for txn in txns:
            if txn.get("risk_score", 0) >= 0.7:
                escalate = True
                risk_level = "HIGH"
                reasons.append(f"Transaction {txn['transaction_id']} has high risk score ({txn['risk_score']}).")
                
        # 4. Retrieval Confidence
        if retrieval_score < self.retrieval_threshold:
            escalate = True
            if risk_level == "LOW":
                risk_level = "MEDIUM"
            reasons.append(f"Low knowledge retrieval score ({retrieval_score:.2f} < {self.retrieval_threshold}).")

        # 5. Safe Auto-Resolution
        if not escalate:
            reasons.append("Safe to automate: High confidence, valid context, low risk.")

        return {
            "action": "ESCALATE" if escalate else "AUTOMATE",
            "risk_level": risk_level,
            "reasons": reasons
        }
