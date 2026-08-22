import re

class ResponseAgent:
    def generate(self, decision: dict, retrieved_docs: list, context: dict):
        if decision["action"] == "ESCALATE":
            reason_str = "; ".join(decision["reasons"])
            return f"Your request has been escalated to our human support team for manual review. (Reason: {reason_str})"
            
        # Automated response based on retrieved docs
        if not retrieved_docs:
            return "I'm sorry, I couldn't find relevant policies to automatically resolve your request."
            
        # Extractive Generation
        doc = retrieved_docs[0]
        # Split into sentences and take top 2
        sentences = [s.strip() + "." for s in re.split(r'[.!?]\s+', doc) if len(s.strip()) > 10]
        response_text = " ".join(sentences[:2])
        
        # Inject context if available
        if context.get("extracted_txns"):
            txn = context["extracted_txns"][0]
            txn_str = f" Regarding transaction {txn['transaction_id']} (Status: {txn['status']}, Refund: {txn['refund_status']}):"
            response_text = txn_str + " " + response_text
            
        return "Based on our commerce policies: " + response_text
