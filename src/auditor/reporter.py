from datetime import date
from pathlib import Path
from typing import Any
from loguru import logger

from src.auditor.sop_validator import Violation


def generate_report(scan_results: list[dict[str, Any]], output_dir: str = "reports") -> str:
    """
    Write a markdown audit report and return the output file path.
    """
    today = date.today().isoformat()
    output_path = Path(output_dir) / f"audit_{today}.md"
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    lines: list[str] = [
        f"# Folder Audit Report — {today}\n",
        f"Scanned {len(scan_results)} active products.\n",
        "---\n",
    ]

    compliant = [r for r in scan_results if not r["missing"]]
    gaps = [r for r in scan_results if r["missing"]]

    lines.append(f"**Compliant:** {len(compliant)}  |  **Has gaps:** {len(gaps)}\n\n")

    if gaps:
        lines.append("## Products with missing folders\n")
        for result in gaps:
            lines.append(f"### {result['product']} ({result['template']} template)\n")
            if not result["folder_exists"]:
                lines.append("- ⚠️ Product folder does not exist in Dropbox\n")
            lines.append("**Missing folders:**\n")
            for folder in result["missing"]:
                lines.append(f"- `{result['product']}/{folder}/`\n")
            if result["extra_files"]:
                lines.append(f"\n**Files at root (should be in subfolders):** {', '.join(result['extra_files'])}\n")
            lines.append("\n")

    if compliant:
        lines.append("## Compliant products\n")
        for result in compliant:
            lines.append(f"- ✅ {result['product']}\n")

    output_path.write_text("".join(lines), encoding="utf-8")
    logger.info(f"Audit report written: {output_path}")
    return str(output_path)


def generate_sop_report(
    scan_results: list[dict[str, Any]],
    violations: list[Violation],
    output_dir: str = "reports",
) -> str:
    """Write a combined scanner and SOP validation report."""
    today = date.today().isoformat()
    output_path = Path(output_dir) / f"sop_audit_{today}.md"
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    lines: list[str] = [
        f"# SOP Audit Report - {today}\n",
        f"Scanned {len(scan_results)} active products.\n",
        "---\n",
    ]

    gaps = [r for r in scan_results if r["missing"]]
    errors = [v for v in violations if v.severity == "error"]
    warnings = [v for v in violations if v.severity == "warning"]
    infos = [v for v in violations if v.severity == "info"]

    lines.append(
        f"**Template gaps:** {len(gaps)}  |  "
        f"**SOP errors:** {len(errors)}  |  "
        f"**SOP warnings:** {len(warnings)}  |  "
        f"**Info:** {len(infos)}\n\n"
    )

    if violations:
        lines.append("## SOP Violations\n")
        for violation in violations:
            fix = "auto-fixable" if violation.auto_fixable else "manual review"
            lines.append(
                f"- **{violation.severity.upper()}** `{violation.rule}` "
                f"({fix}) - `{violation.path}`: {violation.message}\n"
            )
        lines.append("\n")
    else:
        lines.append("## SOP Violations\n\nNo SOP violations found.\n\n")

    if gaps:
        lines.append("## Template Gaps\n")
        for result in gaps:
            lines.append(f"### {result['product']} ({result['template']} template)\n")
            if not result["folder_exists"]:
                lines.append("- Product folder does not exist in Dropbox\n")
            for folder in result["missing"]:
                lines.append(f"- Missing `{result['product']}/{folder}/`\n")
            if result["extra_files"]:
                lines.append(f"- Files at root: {', '.join(result['extra_files'])}\n")
            lines.append("\n")

    output_path.write_text("".join(lines), encoding="utf-8")
    logger.info(f"SOP audit report written: {output_path}")
    return str(output_path)
