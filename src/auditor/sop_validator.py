from dataclasses import dataclass
from pathlib import Path
import re
from typing import Any

import yaml


@dataclass
class Violation:
    severity: str
    product: str
    path: str
    rule: str
    message: str
    auto_fixable: bool


class SOPValidator:
    """Read-only validator for machine-checkable product-line SOP rules."""

    def __init__(self, product_line_path: str, sop_path: str) -> None:
        self.product_line = Path(product_line_path)
        with open(sop_path, encoding="utf-8") as f:
            self._sop: dict[str, Any] = yaml.safe_load(f)

        naming = self._sop.get("naming", {})
        self._sku_folder_re = re.compile(str(naming.get("sku_folder_regex", r"$^")))
        # Single-word tokens use word-boundary matching to avoid false positives
        # (e.g. "TEMP" must not match inside "template").
        self._forbidden_patterns = [
            (re.compile(rf"\b{re.escape(s)}\b", re.IGNORECASE) if " " not in s else None, str(s))
            for s in naming.get("forbidden_substrings", [])
        ]
        self._strip_chars = [str(s) for s in naming.get("strip_chars", [])]
        self._typo_rewrites = {str(k): str(v) for k, v in self._sop.get("typo_rewrites", {}).items()}
        self._required_subfolders = [str(s) for s in self._sop.get("template", {}).get("required_subfolders", [])]
        self._ignored_files = {str(s) for s in self._sop.get("ignored_files", [])}
        self._ignored_product_dirs = {str(s) for s in self._sop.get("ignored_product_dirs", [])}
        self._dump_patterns = [
            re.compile(r"^wetransfer_.*", re.IGNORECASE),
            re.compile(r".*-[0-9]{8}T[0-9]{6}Z-.*", re.IGNORECASE),
        ]

    def validate(self) -> list[Violation]:
        violations: list[Violation] = []
        if not self.product_line.exists():
            return violations

        for product_dir in sorted(self.product_line.iterdir(), key=lambda p: p.name.lower()):
            if not product_dir.is_dir() or product_dir.name.startswith(".") or product_dir.name in self._ignored_product_dirs:
                continue

            product = product_dir.name
            violations.extend(self._validate_name(product, product_dir, product_dir))

            for child in sorted(product_dir.iterdir(), key=lambda p: p.name.lower()):
                if child.name in self._ignored_files:
                    continue
                if child.is_file():
                    violations.append(self._violation(
                        "error",
                        product,
                        child,
                        "file-at-product-root",
                        "File is directly under the product folder root.",
                        False,
                    ))
                    violations.extend(self._validate_dump_name(product, child))
                    continue
                if child.is_dir():
                    violations.extend(self._validate_tree_names(product, child))
                    if self._is_sku_folder(child):
                        violations.extend(self._validate_sku_folder(product, child))

        return violations

    def _validate_sku_folder(self, product: str, sku_dir: Path) -> list[Violation]:
        violations: list[Violation] = []
        child_names = {child.name for child in sku_dir.iterdir() if child.is_dir()}

        for folder in self._required_subfolders:
            if folder not in child_names:
                violations.append(self._violation(
                    "warning",
                    product,
                    sku_dir / folder,
                    "missing-template-folder",
                    f"SKU folder is missing required template folder '{folder}'.",
                    True,
                ))

        for child in sorted(sku_dir.iterdir(), key=lambda p: p.name.lower()):
            if child.name in self._ignored_files:
                continue
            if child.is_file():
                violations.append(self._violation(
                    "error",
                    product,
                    child,
                    "file-at-sku-root",
                    "File is directly under a SKU folder instead of a template subfolder.",
                    False,
                ))
                violations.extend(self._validate_dump_name(product, child))
            elif child.is_dir() and child.name not in self._required_subfolders:
                violations.append(self._violation(
                    "warning",
                    product,
                    child,
                    "extra-subfolder",
                    "SKU folder has a child folder outside the required template set.",
                    False,
                ))

        return violations

    def _validate_tree_names(self, product: str, base: Path) -> list[Violation]:
        violations: list[Violation] = []
        for path in [base, *base.rglob("*")]:
            if path.name in self._ignored_files:
                continue
            violations.extend(self._validate_name(product, path, path))
            violations.extend(self._validate_dump_name(product, path))
        return violations

    def _validate_name(self, product: str, report_path: Path, named_path: Path) -> list[Violation]:
        name = named_path.name
        violations: list[Violation] = []

        for pattern, label in self._forbidden_patterns:
            matched = pattern.search(name) if pattern else label.lower() in name.lower()
            if matched:
                violations.append(self._violation(
                    "error",
                    product,
                    report_path,
                    "forbidden-substring",
                    f"Name contains forbidden substring '{label}'.",
                    False,
                ))

        if name.rstrip() != name:
            violations.append(self._violation(
                "error",
                product,
                report_path,
                "trailing-whitespace",
                "Name has trailing whitespace.",
                True,
            ))

        if any(char in name for char in self._strip_chars):
            violations.append(self._violation(
                "error",
                product,
                report_path,
                "bidi-mark",
                "Name contains a bidi control mark.",
                True,
            ))

        if "(OLD)" in name:
            violations.append(self._violation(
                "warning",
                product,
                report_path,
                "old-suffix",
                "Name contains '(OLD)' and should be reviewed for archive placement.",
                False,
            ))

        for typo, replacement in self._typo_rewrites.items():
            if typo in name:
                rule = "wrong-case-key-files" if typo.lower() == "key files" else "typo-in-name"
                violations.append(self._violation(
                    "error",
                    product,
                    report_path,
                    rule,
                    f"Name contains '{typo}', expected '{replacement}'.",
                    True,
                ))

        if name.lower() == "key files" and name != "Key Files":
            violations.append(self._violation(
                "error",
                product,
                report_path,
                "wrong-case-key-files",
                "Key Files folder has incorrect casing.",
                True,
            ))

        return violations

    def _validate_dump_name(self, product: str, path: Path) -> list[Violation]:
        if any(pattern.match(path.name) for pattern in self._dump_patterns):
            return [self._violation(
                "warning",
                product,
                path,
                "dump-file",
                "Name looks like a Takeout or WeTransfer dump.",
                False,
            )]
        return []

    def _is_sku_folder(self, path: Path) -> bool:
        return bool(self._sku_folder_re.match(path.name))

    def _violation(
        self,
        severity: str,
        product: str,
        path: Path,
        rule: str,
        message: str,
        auto_fixable: bool,
    ) -> Violation:
        return Violation(
            severity=severity,
            product=product,
            path=self._relative_path(path),
            rule=rule,
            message=message,
            auto_fixable=auto_fixable,
        )

    def _relative_path(self, path: Path) -> str:
        try:
            return path.relative_to(self.product_line).as_posix()
        except ValueError:
            return path.as_posix()
