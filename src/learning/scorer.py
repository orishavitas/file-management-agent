from __future__ import annotations

from typing import TYPE_CHECKING, Optional

if TYPE_CHECKING:
    from src.learning.store import LearningStore


class Scorer:
    """
    Combines static certainty (from filing-rules.yaml) with learned pattern history
    to produce a final certainty score (1-5) for display in the review UI.

    The score reflects:
      - How reliable the static rule is (confidence: HIGH/MEDIUM/LOW)
      - How often the agent has been correct for this product+subfolder+rule combo
    """

    def __init__(self, store: "LearningStore") -> None:
        self.store = store

    def score(
        self,
        product: str,
        subfolder: str,
        source_rule: str,
        confidence: str,
        static_certainty: int = 3,
    ) -> int:
        """
        Returns a final certainty score (1-5).

        Args:
            product: Product name matched
            subfolder: Target subfolder
            source_rule: Rule that fired (e.g. "keyword:quote", "ext:.pdf")
            confidence: Static confidence level (HIGH/MEDIUM/LOW)
            static_certainty: Starting certainty from filing-rules.yaml (1-5)
        """
        # LOW confidence always returns 1 — never auto-approve
        if confidence == "LOW":
            return 1

        # Look up learned history for this combination
        patterns = self.store.get_patterns(product)
        pattern = next(
            (p for p in patterns
             if p["subfolder"] == subfolder and p["source_rule"] == source_rule),
            None,
        )

        learned = self._learned_certainty(pattern)

        # Conflict check: more wrong than correct → certainty 1
        if pattern and pattern["wrong_count"] > pattern["correct_count"]:
            return 1

        if confidence == "HIGH":
            if learned is None:
                return 3  # No history yet — conservative default
            return learned

        if confidence == "MEDIUM":
            if learned is None:
                return min(static_certainty, 2)
            return min(learned, 3)  # MEDIUM capped at 3

        return 1  # Fallback

    def _learned_certainty(self, pattern: Optional[dict]) -> Optional[int]:
        """Convert pattern stats to a certainty score (1-5), or None if no history."""
        if pattern is None:
            return None
        total = pattern["correct_count"] + pattern["wrong_count"]
        if total == 0:
            return None

        correct = pattern["correct_count"]
        accuracy = correct / total

        if accuracy >= 0.95 and total >= 10:
            return 5
        elif accuracy >= 0.85 and total >= 5:
            return 4
        elif accuracy >= 0.70:
            return 3
        elif accuracy >= 0.50:
            return 2
        else:
            return 1
