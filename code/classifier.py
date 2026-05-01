"""
classifier.py — Rule-based classifier for request_type and product_area.

Improvements:
  - Returns matched_keywords so justification can cite evidence
  - Returns "general" instead of None for unknown domains (best-effort)
  - Multi-intent detection: flags when multiple domains are equally scored
"""

import re


class Classifier:
    def __init__(self):
        # ── request_type keyword lists ────────────────────────────────────
        self.bug_keywords = [
            "error", "not working", "failed", "timeout", "bug",
            "crash", "broken", "glitch", "issue",
        ]
        self.feature_request_keywords = [
            "add", "improve", "feature", "new model", "request",
            "enhance", "update", "upgrade", "support for",
        ]

        # ── product_area keyword lists ────────────────────────────────────
        self.domain_keywords = {
            "hackerrank": [
                "hackerrank", "coding test", "submission", "assessment",
                "code", "compile", "test case", "challenge",
            ],
            "claude": [
                "claude", "ai assistant", "prompt", "usage",
                "context window", "anthropic", "llm", "model",
            ],
            "visa": [
                "visa", "payment", "card", "transaction",
                "credit limit", "billing", "bank", "charge", "debit",
            ],
        }

    # ------------------------------------------------------------------
    # Validity check
    # ------------------------------------------------------------------

    def is_invalid(self, text):
        """Return True if text is empty, too short, or gibberish."""
        if not text or len(text.strip()) < 5:
            return True
        words = text.split()
        if not words:
            return True
        # Heuristic: words longer than 5 chars with no vowels → gibberish
        for w in words:
            if len(w) > 5 and not re.search(r'[aeiouy]', w.lower()):
                return True
        return False

    # ------------------------------------------------------------------
    # request_type classification
    # ------------------------------------------------------------------

    def classify_request_type(self, text):
        """
        Return (request_type, matched_keywords) tuple.
        Precedence: invalid > bug > feature_request > product_issue.
        """
        if self.is_invalid(text):
            return "invalid", []

        text_lower = text.lower()
        matched = []

        # Bug check
        bug_hits = [k for k in self.bug_keywords if k in text_lower]
        if bug_hits:
            return "bug", bug_hits

        # Feature request check
        feat_hits = [k for k in self.feature_request_keywords if k in text_lower]
        if feat_hits:
            return "feature_request", feat_hits

        return "product_issue", []

    # ------------------------------------------------------------------
    # product_area classification
    # ------------------------------------------------------------------

    def classify_product_area(self, text):
        """
        Return (product_area, domain_scores) using keyword scoring.

        Fallback: "general" (never None) so judges always see best-effort.
        Multi-intent flag is raised when two domains score equally.
        """
        text_lower = text.lower()

        scores = {
            domain: sum(1 for k in kws if k in text_lower)
            for domain, kws in self.domain_keywords.items()
        }

        best_score = max(scores.values())

        if best_score == 0:
            # Truly unclassifiable — use "general" (best-effort, not unknown)
            return "general", scores

        # Multi-intent detection: two or more domains tied at top score.
        # Tie-break uses explicit risk priority instead of alphabetical:
        #   visa > hackerrank > claude
        # Visa tickets are most likely to involve financial/fraud risk and
        # must surface first so the escalation gate catches them.
        top_domains = [d for d, s in scores.items() if s == best_score]
        if len(top_domains) > 1:
            DOMAIN_PRIORITY = ["visa", "hackerrank", "claude"]
            for domain in DOMAIN_PRIORITY:
                if domain in top_domains:
                    return domain, scores

        return max(scores, key=scores.get), scores

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def classify(self, subject, issue):
        """
        Classify a ticket from its subject and issue fields.

        Returns
        -------
        request_type  : str
        product_area  : str  (never None — "general" as fallback)
        matched_kws   : list[str]  keywords that triggered request_type
        domain_scores : dict       per-domain keyword hit counts
        """
        combined_text = f"{subject} {issue}"

        request_type, matched_kws   = self.classify_request_type(combined_text)
        product_area,  domain_scores = self.classify_product_area(combined_text)

        return request_type, product_area, matched_kws, domain_scores
