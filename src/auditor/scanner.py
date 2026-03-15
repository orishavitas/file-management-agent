from pathlib import Path
from typing import Any
import yaml
from loguru import logger


class Scanner:
    """
    Walks the product line directory and compares each product folder
    against its expected template structure from filing-rules.yaml.
    """

    def __init__(self, product_line_path: str, rules_path: str) -> None:
        self.product_line = Path(product_line_path)
        with open(rules_path, encoding="utf-8") as f:
            self._rules = yaml.safe_load(f)

    def scan(self) -> list[dict[str, Any]]:
        """
        Returns a list of dicts, one per active product found in the product line:
          {product, template, present, missing, extra_files}
        """
        templates = self._rules.get("folder_templates", {})
        results = []
        logger.debug(f"Scanning {len(self._rules['products'])} products for gaps")

        for product in self._rules["products"]:
            if product.get("status") == "archive":
                continue

            name = product["name"]
            template_key = product.get("folder_template", "minimal")
            expected: list[str] = templates.get(template_key, []) or []

            product_dir = self.product_line / name
            if not product_dir.exists():
                # Product folder missing entirely
                results.append({
                    "product": name,
                    "template": template_key,
                    "present": [],
                    "missing": expected,
                    "extra_files": [],
                    "folder_exists": False,
                })
                continue

            # Walk actual subfolders (up to 2 levels deep)
            present = self._get_subfolders(product_dir)
            missing = [e for e in expected if e not in present]

            # Files at root (should be in subfolders)
            extra_files = [
                f.name for f in product_dir.iterdir()
                if f.is_file() and not f.name.startswith(".")
            ]

            results.append({
                "product": name,
                "template": template_key,
                "present": present,
                "missing": missing,
                "extra_files": extra_files,
                "folder_exists": True,
            })

        return results

    def _get_subfolders(self, base: Path) -> list[str]:
        """Return relative subfolder paths (up to 2 levels deep) as 'parent/child' strings."""
        subfolders = []
        for item in base.iterdir():
            if item.is_dir():
                subfolders.append(item.name)
                for child in item.iterdir():
                    if child.is_dir():
                        subfolders.append(f"{item.name}/{child.name}")
        return subfolders
