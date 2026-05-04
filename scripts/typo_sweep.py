from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import yaml


@dataclass(frozen=True)
class RenamePlan:
    source: Path
    dest: Path


@dataclass(frozen=True)
class SweepResult:
    planned: int
    renamed: int
    skipped: int
    errors: int


def load_sop(sop_path: str) -> dict[str, Any]:
    with open(sop_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def normalize_name(name: str, sop: dict[str, Any]) -> str:
    normalized = name
    for old, new in sop.get("typo_rewrites", {}).items():
        normalized = normalized.replace(str(old), str(new))

    for char in sop.get("naming", {}).get("strip_chars", []):
        normalized = normalized.replace(str(char), "")

    if sop.get("naming", {}).get("trim_trailing_whitespace", False):
        normalized = normalized.rstrip()

    return normalized


def collect_renames(product_line_path: str, sop_path: str) -> list[RenamePlan]:
    root = Path(product_line_path)
    sop = load_sop(sop_path)
    plans: list[RenamePlan] = []

    for path in root.rglob("*"):
        if not path.is_dir():
            continue
        new_name = normalize_name(path.name, sop)
        if new_name and new_name != path.name:
            plans.append(RenamePlan(source=path, dest=path.with_name(new_name)))

    return sorted(plans, key=lambda plan: len(plan.source.parts), reverse=True)


def run_sweep(product_line_path: str, sop_path: str, dry_run: bool = True) -> SweepResult:
    root = Path(product_line_path)
    plans = collect_renames(product_line_path, sop_path)

    if dry_run:
        print("[DRY RUN] Would rename:")
        for plan in plans:
            print(f"  {plan.source.relative_to(root).as_posix()}")
            print(f"-> {plan.dest.relative_to(root).as_posix()}")
        print(f"Summary: {len(plans)} planned, 0 renamed, 0 skipped, 0 errors")
        return SweepResult(planned=len(plans), renamed=0, skipped=0, errors=0)

    renamed = 0
    skipped = 0
    errors = 0
    for plan in plans:
        if not plan.source.exists() or plan.dest.exists():
            skipped += 1
            continue
        try:
            plan.source.rename(plan.dest)
            renamed += 1
            print(f"Renamed: {plan.source.relative_to(root).as_posix()} -> {plan.dest.relative_to(root).as_posix()}")
        except OSError as exc:
            errors += 1
            print(f"Error: {plan.source.relative_to(root).as_posix()} ({exc})")

    print(f"Summary: {renamed} renamed, {skipped} skipped, {errors} errors")
    return SweepResult(planned=len(plans), renamed=renamed, skipped=skipped, errors=errors)


def main() -> None:
    parser = argparse.ArgumentParser(description="Dry-run-first product-line typo sweep")
    parser.add_argument("product_line_path", help="Product line folder to scan")
    parser.add_argument("--sop", default="config/structure-sop.yaml", help="Path to structure SOP YAML")
    parser.add_argument("--dry-run", action="store_true", default=True, help="Preview renames without changing files")
    parser.add_argument("--no-dry-run", action="store_false", dest="dry_run", help="Actually rename folders")
    args = parser.parse_args()

    run_sweep(args.product_line_path, args.sop, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
