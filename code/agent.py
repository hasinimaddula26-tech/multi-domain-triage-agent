"""
agent.py — Orchestrator for the Multi-Domain Support Triage Agent.

Pipeline (strict order per ticket):
    1. Preprocess   → clean raw ticket fields
    2. Classify     → request_type + product_area
    3. Retrieve     → top-k corpus chunks (domain-restricted, TF-IDF)
    4. Decide       → risk assessment → "replied" or "escalated"
    5. Generate     → extractive response or escalation message
    6. Justify      → human-readable reasoning string

The agent is a pure orchestrator: NO business logic lives here.
All logic is delegated to the four specialist modules.
"""

import os
import sys
import pandas as pd

# Ensure sibling modules in code/ are importable when run as python code/main.py
sys.path.insert(0, os.path.dirname(__file__))

from utils import clean_text, setup_logger, save_tickets
from classifier import Classifier
from retriever import Retriever
from decision_engine import DecisionEngine
from generator import Generator

logger = setup_logger("Agent")

# Output column order — must match spec exactly
OUTPUT_COLUMNS = ["status", "product_area", "response", "justification", "request_type"]


class SupportTriageAgent:
    """
    End-to-end orchestrator that processes a CSV of support tickets and
    writes a structured triage decision for each row.

    Parameters
    ----------
    data_dir : str
        Path to the local corpus root (must contain hackerrank/, claude/, visa/).
    confidence_threshold : float
        Minimum TF-IDF cosine similarity to allow a "replied" decision.
    top_k : int
        Number of corpus chunks returned per retrieval call.
    """

    def __init__(self, data_dir="data", confidence_threshold=0.1, top_k=2):
        self.data_dir = data_dir

        # Instantiate each module once — reused across all tickets.
        self._classifier     = Classifier()
        self._retriever      = Retriever(data_dir=data_dir)
        self._decision_engine = DecisionEngine(confidence_threshold=confidence_threshold)
        self._generator      = Generator()

        self.top_k = top_k
        logger.info(
            "SupportTriageAgent initialised | data_dir=%s | "
            "confidence_threshold=%.2f | top_k=%d",
            data_dir, confidence_threshold, top_k,
        )

    # ------------------------------------------------------------------
    # Public API — process one ticket row
    # ------------------------------------------------------------------

    def process_ticket(self, row):
        """
        Process a single support ticket row (pandas Series or dict).

        Parameters
        ----------
        row : dict-like
            Must contain at minimum 'subject' and 'issue'.
            Optional: 'ticket_id', 'company'.

        Returns
        -------
        dict with keys: status, product_area, response, justification, request_type
        """
        ticket_id = row.get("ticket_id", "N/A")
        logger.info("Processing ticket_id=%s", ticket_id)

        # ── Step 1: Preprocess ────────────────────────────────────────────
        subject  = clean_text(str(row.get("subject", "")))
        issue    = clean_text(str(row.get("issue", "")))
        company  = str(row.get("company", "")).strip().lower()
        combined_text = f"{subject} {issue}".strip()
        logger.debug("ticket_id=%s | cleaned text: %r", ticket_id, combined_text)

        # ── Step 2: Classification ────────────────────────────────────────
        # Classifier returns a 4-tuple: (request_type, product_area,
        # matched_kws, domain_scores).  product_area is always a string
        # ('general' as fallback — never None) so no null-checks needed.
        request_type, product_area, matched_kws, domain_scores = \
            self._classifier.classify(subject, issue)

        # Company-column hint: upgrade 'general' if the ticket column says so
        if product_area == "general" and company in ("hackerrank", "claude", "visa"):
            product_area = company
            logger.info(
                "ticket_id=%s | product_area upgraded from 'general' via company hint: %s",
                ticket_id, product_area,
            )

        logger.info(
            "ticket_id=%s | request_type=%s | product_area=%s | kws=%s",
            ticket_id, request_type, product_area, matched_kws,
        )

        # ── Step 3: Retrieve ─────────────────────────────────────────────
        # Skip retrieval for 'general' domain — no matching corpus folder.
        # Multi-intent note: if domain is ambiguous the decision engine will
        # escalate; we still attempt retrieval on the best-guess domain.
        retrieval_domain = product_area if product_area != "general" else None
        docs, confidence = self._retriever.retrieve(
            query=combined_text,
            product_area=retrieval_domain,
            top_k=self.top_k,
        )
        logger.info(
            "ticket_id=%s | retrieved %d chunk(s) | confidence=%.3f",
            ticket_id, len(docs), confidence,
        )

        # ── Hard guard: no meaningful evidence → force escalate ──────────
        # Even if confidence passes threshold, thin chunks cannot produce
        # a reliable answer. Catches edge cases where corpus is sparse.
        all_chunks_thin = docs and all(
            len(d.strip()) < 40 for d in docs
        )
        if all_chunks_thin:
            logger.info(
                "ticket_id=%s | all %d chunk(s) too thin (<40 chars) — forcing escalation",
                ticket_id, len(docs),
            )
            docs, confidence = [], 0.0

        # ── Step 4: Decide ───────────────────────────────────────────────
        # Pass keyword evidence + evidence count for a rich justification.
        # Gate priority: security/fraud > billing > account_access >
        #                invalid > general > bug > feature_request > low-conf
        status, justification = self._decision_engine.decide(
            ticket_text=combined_text,
            request_type=request_type,
            product_area=product_area,
            retrieval_score=confidence,
            matched_kws=matched_kws,
            domain_scores=domain_scores,
            num_docs=len(docs),
        )
        logger.info("ticket_id=%s | status=%s", ticket_id, status)

        # ── Step 5: Generate response ────────────────────────────────────
        response = self._generator.generate(
            status=status, top_chunks=docs, product_area=product_area
        )

        # ── Package result ───────────────────────────────────────────────
        return {
            "status":        status,
            "product_area":  product_area,   # always a string ('general' if unresolved)
            "response":      response,
            "justification": justification,
            "request_type":  request_type,
        }

    # ------------------------------------------------------------------
    # Public API — run full pipeline over a CSV file
    # ------------------------------------------------------------------

    def run(self, input_path, output_path):
        """
        Load tickets from input_path, process each, and write output_path.

        Parameters
        ----------
        input_path : str
            Path to support_tickets.csv.
        output_path : str
            Destination path for output.csv.
        """
        logger.info("Loading tickets from: %s", input_path)
        df = pd.read_csv(input_path)
        df.columns = [c.strip().lower() for c in df.columns]

        outputs = []
        for idx, row in df.iterrows():
            result = self.process_ticket(row)
            outputs.append(result)

        output_df = pd.DataFrame(outputs, columns=OUTPUT_COLUMNS)
        save_tickets(output_df, output_path)
        logger.info("Output written to: %s", output_path)

        # ── Terminal summary table ────────────────────────────────────────
        print("\n" + "=" * 72)
        print(f"  Support Triage Agent  |  {len(output_df)} ticket(s) processed")
        print("=" * 72)
        for i, r in output_df.iterrows():
            print(
                f"  [{i+1:>2}] {r['status']:<10} | "
                f"{r['request_type']:<16} | {r['product_area']}"
            )
        print("=" * 72)
        print(f"  Output saved -> {output_path}")
        print("=" * 72 + "\n")
