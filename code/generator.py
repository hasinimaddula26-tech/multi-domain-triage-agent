"""
generator.py — Extractive response generation from retrieved corpus chunks.

Improvements:
  - Domain-aware prefix: "According to Visa support guidelines..."
  - Jaccard dedup: drops near-duplicate sentences (overlap > 0.6)
  - Response capped at 3 sentences — concise, intentional
  - No-evidence hard guard: escalates if all chunks are too thin (<40 chars)
  - Sentences individually capitalised and punctuated
  - Strict corpus grounding: zero hallucination
"""

import re


class Generator:
    MAX_SENTENCES = 3          # keep replies tight: 2–3 sentences
    JACCARD_THRESHOLD = 0.6    # overlap ratio above which a sentence is a duplicate
    MIN_CHUNK_LENGTH  = 40     # minimum characters for a chunk to be considered meaningful

    ESCALATION_MESSAGE = (
        "Your issue requires further review by our support team. "
        "It has been escalated to a human agent who will follow up with you shortly."
    )

    # Map domain keys → human-readable names for the response prefix
    _DOMAIN_LABELS = {
        "hackerrank": "HackerRank support documentation",
        "claude":     "Claude support documentation",
        "visa":       "Visa support guidelines",
    }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _clean_sentence(self, sentence):
        """Capitalise first letter and ensure sentence ends with a period."""
        sentence = sentence.strip()
        if not sentence:
            return ""
        sentence = sentence[0].upper() + sentence[1:]
        if not sentence.endswith(('.', '!', '?')):
            sentence += '.'
        return sentence

    @staticmethod
    def _jaccard(a, b):
        """Token-level Jaccard similarity between two strings."""
        sa, sb = set(a.lower().split()), set(b.lower().split())
        return len(sa & sb) / max(1, len(sa | sb))

    def _is_near_duplicate(self, candidate, accepted):
        """
        Return True if candidate is too similar to any already-accepted sentence.
        Uses Jaccard overlap with JACCARD_THRESHOLD.
        """
        return any(self._jaccard(candidate, a) > self.JACCARD_THRESHOLD for a in accepted)

    def _extract_sentences(self, chunks):
        """
        Split chunks into sentences, clean, deduplicate (exact + near-duplicate),
        and cap at MAX_SENTENCES.

        Returns
        -------
        list[str] — up to MAX_SENTENCES clean, unique sentences
        """
        exact_seen = set()
        accepted   = []   # near-dup check happens against this list

        for chunk in chunks:
            # Split on sentence-ending punctuation
            raw_sentences = re.split(r'(?<=[.!?])\s+', chunk.strip())
            for sent in raw_sentences:
                if len(accepted) >= self.MAX_SENTENCES:
                    break
                cleaned = self._clean_sentence(sent)
                if not cleaned:
                    continue
                # Exact dedup
                if cleaned in exact_seen:
                    continue
                # Near-duplicate guard (Jaccard)
                if self._is_near_duplicate(cleaned, accepted):
                    continue
                exact_seen.add(cleaned)
                accepted.append(cleaned)

            if len(accepted) >= self.MAX_SENTENCES:
                break

        return accepted

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def generate(self, status, top_chunks, product_area=None):
        """
        Generate a grounded, structured response.

        Parameters
        ----------
        status       : "replied" | "escalated"
        top_chunks   : list[str] — corpus excerpts from the retriever
        product_area : str | None — used to build a domain-specific prefix

        Returns
        -------
        str — a clean, concise (≤3 sentences) support reply, or escalation msg
        """
        if status == "escalated" or not top_chunks:
            return self.ESCALATION_MESSAGE

        # Hard guard: all retrieved chunks are too thin to be meaningful
        if all(len(d.strip()) < self.MIN_CHUNK_LENGTH for d in top_chunks):
            return self.ESCALATION_MESSAGE

        sentences = self._extract_sentences(top_chunks)
        if not sentences:
            return self.ESCALATION_MESSAGE

        # Domain-aware framing prefix
        label    = self._DOMAIN_LABELS.get(product_area, "our support documentation")
        body     = " ".join(sentences)
        response = f"According to {label}: {body}"
        return response
