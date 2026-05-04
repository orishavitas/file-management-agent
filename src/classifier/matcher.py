import re
from pathlib import Path
from typing import Optional
import yaml  # type: ignore
from src.classifier.base import ClassificationResult
from src.classifier.routing import RouteDecision, build_route


class Matcher:
    """
    Two-stage classifier:
      1. Product match: filename against product names/aliases/SKUs
      2. Subfolder match: keyword rules first (higher priority), then extension rules
    Returns None for ignored files (temp files, system files).
    Returns LOW confidence for no-product or multi-product matches.
    """

    def __init__(self, rules_path: str) -> None:
        self._data = self._load_yaml(rules_path)
        self._ignore_patterns = [
            re.compile(
                r"(?i)^" + re.escape(p).replace(r"\*", ".*") + r"$"
            )
            for p in self._data.get("ignore", [])
        ]

    @staticmethod
    def _load_yaml(path: str) -> dict:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f)

    def classify(
        self,
        filepath: str,
        product_line_path: str | None = None,
    ) -> Optional[ClassificationResult]:
        name = Path(filepath).name
        stem = Path(filepath).stem.lower()
        ext = Path(filepath).suffix.lower()

        # Stage 0: ignore check
        if self._should_ignore(name):
            return None

        # Stage 1: product match
        matched_products = self._match_products(stem)

        if len(matched_products) == 0:
            return ClassificationResult(
                source_path=filepath,
                product=None,
                subfolder=None,
                dest_path=None,
                confidence="LOW",
                source_rule="no_product_match",
                candidates=self._top_candidates(stem),
            )

        if len(matched_products) > 1:
            return ClassificationResult(
                source_path=filepath,
                product=None,
                subfolder=None,
                dest_path=None,
                confidence="LOW",
                source_rule="ambiguous_multi_product",
                candidates=[p["name"] for p in matched_products[:3]],
            )

        product = matched_products[0]

        # Stage 2: subfolder match (keyword rules first, extension rules fallback)
        subfolder, confidence, rule = self._match_subfolder(stem, ext)

        if subfolder is None:
            dest_path = None
            routed_subfolder = None
            if product_line_path is not None:
                route = self.build_dest_path(
                    product_line_path=product_line_path,
                    product=product["name"],
                    source_path=filepath,
                    subfolder=None,
                    confidence="LOW",
                )
                dest_path = route.dest_path
                routed_subfolder = route.subfolder
            return ClassificationResult(
                source_path=filepath,
                product=product["name"],
                subfolder=routed_subfolder,
                dest_path=dest_path,
                confidence="LOW",
                source_rule="no_subfolder_rule",
            )

        dest_path = None
        routed_subfolder = subfolder
        if product_line_path is not None:
            route = self.build_dest_path(
                product_line_path=product_line_path,
                product=product["name"],
                source_path=filepath,
                subfolder=subfolder,
                confidence=confidence,
            )
            dest_path = route.dest_path
            routed_subfolder = route.subfolder

        return ClassificationResult(
            source_path=filepath,
            product=product["name"],
            subfolder=routed_subfolder,
            dest_path=dest_path,
            confidence=confidence,
            source_rule=rule,
        )

    def build_dest_path(
        self,
        product_line_path: str,
        product: str,
        source_path: str,
        subfolder: str | None,
        confidence: str,
    ) -> RouteDecision:
        return build_route(
            product_line_path=product_line_path,
            product=product,
            source_path=source_path,
            matched_subfolder=subfolder,
            confidence=confidence,
        )

    def _should_ignore(self, filename: str) -> bool:
        return any(p.match(filename) for p in self._ignore_patterns)

    def _match_products(self, stem: str) -> list[dict]:
        """Match stem against product aliases and SKU prefixes. Longest alias first to avoid false matches."""
        matched = []
        for product in self._data["products"]:
            # Sort aliases longest-first to avoid "cling" matching before "cling 2"
            aliases = sorted(
                [a.lower() for a in product.get("aliases", [])],
                key=len, reverse=True
            )
            sku = product.get("sku_prefix", "").lower()
            if any(alias in stem for alias in aliases if alias):
                matched.append(product)
            elif sku and sku in stem:
                if product not in matched:
                    matched.append(product)
        return matched

    def _top_candidates(self, stem: str) -> list[str]:
        """Return product names with partial word overlap for LOW confidence hints."""
        scores: list[tuple[int, str]] = []
        words = set(re.findall(r"\w+", stem))
        for product in self._data["products"]:
            aliases = [a.lower() for a in product.get("aliases", [])]
            alias_words = set(w for a in aliases for w in re.findall(r"\w+", a))
            overlap = len(words & alias_words)
            if overlap > 0:
                scores.append((overlap, product["name"]))
        scores.sort(reverse=True)
        return [name for _, name in scores[:3]]

    def _match_subfolder(self, stem: str, ext: str) -> tuple[Optional[str], str, str]:
        """Returns (subfolder, confidence, rule_name). Keyword rules override extension rules."""
        ext_subfolder: Optional[str] = None
        ext_confidence = "LOW"
        ext_rule = "no_rule"

        # Check extension rules first (as fallback)
        for rule in self._data.get("extension_rules", []):
            if ext in rule["extensions"]:
                ext_subfolder = rule["subfolder"]
                ext_confidence = rule["confidence"]
                ext_rule = f"ext:{ext}"
                break

        # Check keyword rules — higher priority, override extension result
        for rule in self._data.get("keyword_rules", []):
            for kw in rule["keywords"]:
                kw_norm = kw.lower().replace(" ", "_")
                stem_norm = stem.replace(" ", "_").replace("-", "_")
                if kw_norm in stem_norm or kw.lower() in stem:
                    return rule["subfolder"], rule["confidence"], f"keyword:{kw}"

        return ext_subfolder, ext_confidence, ext_rule
