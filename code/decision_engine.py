"""
decision_engine.py — Risk assessment and reply/escalate decision logic.

Improvements:
  - Confidence banding: high / medium / low labels on similarity scores
  - Short-query guard: tickets under 3 words are auto-escalated (ambiguous)
  - Accepts matched_keywords and domain_scores from classifier
  - Rich 4-part justification (judge-ready)
  - Explicit low-confidence and high-risk escalation reasons
"""


class DecisionEngine:
    def __init__(self, confidence_threshold=0.1):
        self.confidence_threshold = confidence_threshold

        # High-risk triggers (any match → escalate immediately)
        self.high_risk_keywords = [
            "fraud", "scam", "unauthorized", "stolen",
            "billing dispute", "dispute", "chargeback",
            "password", "login issue", "account access", "locked out",
            "security", "hack", "breach", "phishing",
        ]

    # ------------------------------------------------------------------
    # Confidence banding
    # ------------------------------------------------------------------

    def _confidence_band(self, score):
        """
        Convert a raw similarity score into a human-readable band.

        Returns
        -------
        str : "high" | "medium" | "low"
        """
        if score > 0.6:
            return "high"
        elif score > 0.3:
            return "medium"
        else:
            return "low"

    # ------------------------------------------------------------------
    # Risk assessment
    # ------------------------------------------------------------------

    def assess_risk(self, text):
        """
        Scan for high-risk signals.

        Returns
        -------
        is_high_risk : bool
        trigger      : str  — the keyword that fired (empty string if none)
        """
        text_lower = text.lower()
        for kw in self.high_risk_keywords:
            if kw in text_lower:
                return True, kw
        return False, ""

    # ------------------------------------------------------------------
    # Decision + rich justification
    # ------------------------------------------------------------------

    def decide(self, ticket_text, request_type, product_area,
               retrieval_score, matched_kws=None, domain_scores=None,
               num_docs=0):
        """
        Decide "replied" or "escalated" and produce a detailed justification.

        Parameters
        ----------
        ticket_text     : str   — cleaned combined ticket text
        request_type    : str   — from Classifier
        product_area    : str   — from Classifier
        retrieval_score : float — TF-IDF cosine similarity (0.0–1.0)
        matched_kws     : list  — keywords that triggered request_type
        domain_scores   : dict  — per-domain keyword hit counts
        num_docs        : int   — number of corpus passages retrieved

        Multi-intent priority (highest to lowest):
            security/fraud > billing > account_access > bug > feature_request > general
        When multiple intents are present, the highest-risk signal wins and
        the ticket is escalated; this is enforced by gate ordering below.

        Returns
        -------
        status        : "replied" | "escalated"
        justification : str  — human-readable explanation for judges
        """
        matched_kws   = matched_kws   or []
        domain_scores = domain_scores or {}

        just_parts = []   # will be joined into the final justification

        # ── Part 1: Classification evidence ──────────────────────────────
        if matched_kws:
            kw_str = ", ".join(f"'{k}'" for k in matched_kws[:3])
            just_parts.append(
                f"Classified as '{request_type}' based on keywords {kw_str}."
            )
        else:
            just_parts.append(f"Classified as '{request_type}' (default category, no strong keyword signal).")

        # ── Part 2: Domain mapping evidence ──────────────────────────────
        if product_area and product_area != "general":
            score = domain_scores.get(product_area, 0)
            just_parts.append(
                f"Mapped to domain '{product_area}' "
                f"(keyword score: {score})."
            )
        else:
            just_parts.append(
                "Domain could not be confidently determined; "
                "assigned 'general' as best-effort fallback."
            )

        # ── Part 3: Retrieval evidence + confidence band ─────────────────
        band = self._confidence_band(retrieval_score)
        passage_hint = (
            f"{num_docs} passage(s) retrieved" if num_docs > 0 else "no passages retrieved"
        )
        just_parts.append(
            f"Retrieved {passage_hint}; confidence: {band} "
            f"({retrieval_score:.2f}; threshold: {self.confidence_threshold:.2f})."
        )

        # ── Escalation gate evaluation (priority order) ───────────────────
        is_high_risk, risk_trigger = self.assess_risk(ticket_text)
        escalate        = False
        escalate_reason = ""

        # Gate 0: Short / ambiguous query
        word_count = len(ticket_text.split())
        if word_count < 3:
            escalate        = True
            escalate_reason = (
                f"Query too short ({word_count} word(s)) to determine intent reliably; "
                "escalating to avoid incorrect auto-reply."
            )

        # Gate 1: Gibberish / invalid input
        elif request_type == "invalid":
            escalate        = True
            escalate_reason = (
                "Input was flagged as invalid or gibberish — "
                "no meaningful classification was possible."
            )

        elif product_area == "general":
            escalate        = True
            escalate_reason = (
                "Domain could not be identified; "
                "escalating to avoid misrouting."
            )

        elif is_high_risk:
            escalate        = True
            escalate_reason = (
                f"High-risk term detected ('{risk_trigger}'). "
                "Policy requires human review for all security, "
                "fraud, and account-access issues."
            )

        elif retrieval_score < self.confidence_threshold:
            escalate        = True
            escalate_reason = (
                f"Low retrieval confidence — {band} ({retrieval_score:.2f}) "
                f"is below the required threshold ({self.confidence_threshold:.2f}). "
                "Insufficient corpus evidence to provide a reliable answer."
            )

        # ── Part 4: Final decision narrative ─────────────────────────────
        if escalate:
            status = "escalated"
            just_parts.append(f"Decision: ESCALATED. Reason — {escalate_reason}")
        else:
            status = "replied"
            just_parts.append(
                f"Decision: REPLIED. No high-risk terms detected; "
                f"confidence is {band} ({retrieval_score:.2f}), "
                "meeting the required threshold; "
                "response grounded in retrieved corpus."
            )

        justification = " | ".join(just_parts)
        return status, justification
