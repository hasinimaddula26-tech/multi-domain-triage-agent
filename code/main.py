"""
main.py — Entry point for the Multi-Domain Support Triage Agent.

Usage:
    python code/main.py
"""

import os
import sys

# Allow imports from the code/ directory
sys.path.insert(0, os.path.dirname(__file__))

from agent import SupportTriageAgent


def main():
    input_file  = "support_tickets/support_tickets.csv"
    output_file = "support_tickets/output.csv"

    agent = SupportTriageAgent()
    agent.run(input_file, output_file)

    print("Processing complete. Output saved to:", output_file)


if __name__ == "__main__":
    main()
