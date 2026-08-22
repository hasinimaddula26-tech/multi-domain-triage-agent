import re
from backend.app.mock_db import get_transaction, get_customer

class ContextAgent:
    def __init__(self):
        # Regex to find txn_... format
        self.txn_pattern = re.compile(r"txn_\w+")
        self.cust_pattern = re.compile(r"cust_\w+")

    def extract_and_enrich(self, text: str):
        txn_matches = self.txn_pattern.findall(text)
        cust_matches = self.cust_pattern.findall(text)
        
        context = {
            "extracted_txns": [],
            "extracted_custs": [],
            "tool_calls": []
        }
        
        for tx_id in txn_matches:
            txn_data = get_transaction(tx_id)
            tool_call = {"tool": "get_transaction", "params": tx_id, "status": "SUCCESS" if txn_data else "NOT_FOUND"}
            context["tool_calls"].append(tool_call)
            if txn_data:
                context["extracted_txns"].append(txn_data)
                
        for cust_id in cust_matches:
            cust_data = get_customer(cust_id)
            tool_call = {"tool": "get_customer", "params": cust_id, "status": "SUCCESS" if cust_data else "NOT_FOUND"}
            context["tool_calls"].append(tool_call)
            if cust_data:
                context["extracted_custs"].append(cust_data)
                
        return context
