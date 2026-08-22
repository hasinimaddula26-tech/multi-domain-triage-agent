class IntentAgent:
    def __init__(self):
        self.taxonomy = {
            "PAYMENT_FAILED": ["failed", "deducted but", "not went through", "error in payment", "declined"],
            "REFUND_REQUEST": ["want a refund", "cancel order", "money back", "return item"],
            "REFUND_PENDING": ["where is my refund", "refund not received", "refund status", "how long refund", "haven't received it"],
            "DUPLICATE_PAYMENT": ["charged twice", "double charge", "paid two times", "duplicate", "same transaction"],
            "SETTLEMENT_ISSUE": ["settlement pending", "money not in bank", "merchant account"],
            "SUSPICIOUS_TRANSACTION": ["don't recognize", "fraud", "scam", "stolen", "unauthorized", "suspicious"],
            "GENERAL_QUERY": ["help", "support", "issue", "problem"]
        }

    def classify(self, text: str):
        text_lower = text.lower()
        scores = {intent: 0 for intent in self.taxonomy}
        matched_kws = []
        
        for intent, kws in self.taxonomy.items():
            for kw in kws:
                if kw in text_lower:
                    scores[intent] += 1
                    matched_kws.append(kw)
        
        best_score = max(scores.values()) if scores else 0
        if best_score == 0:
            # Fallback for ambiguous
            return "AMBIGUOUS_REQUEST", [], 0.10

        # Calculate a pseudo-confidence score (heuristic based on matches vs length)
        # More matches in a shorter query = higher confidence
        word_count = len(text_lower.split())
        confidence = min(0.95, 0.5 + (best_score * 0.15))
        if word_count < 3:
            confidence = min(confidence, 0.40) # Penalty for too short

        # Find all intents with the best score
        top_intents = [intent for intent, score in scores.items() if score == best_score]
        
        # Priority tie-breaker
        priority = ["SUSPICIOUS_TRANSACTION", "DUPLICATE_PAYMENT", "PAYMENT_FAILED", "REFUND_PENDING", "REFUND_REQUEST", "SETTLEMENT_ISSUE", "GENERAL_QUERY"]
        for p in priority:
            if p in top_intents:
                # High risk intents get a confidence boost to ensure they trip guardrails
                if p in ["SUSPICIOUS_TRANSACTION"]:
                    confidence = 0.99
                return p, matched_kws, round(confidence, 2)
                
        return top_intents[0], matched_kws, round(confidence, 2)
