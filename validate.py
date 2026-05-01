import pandas as pd

df = pd.read_csv('support_tickets/output.csv')
sep = "=" * 70

for i, r in df.iterrows():
    print(f"\n[Ticket {i+1}]  status={r['status']}  |  type={r['request_type']}  |  area={r['product_area']}")
    print(f"JUSTIFICATION:\n  {r['justification']}")
    print(f"RESPONSE:\n  {r['response']}")
    print(sep)
