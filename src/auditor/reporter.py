from datetime import date
from pathlib import Path
from typing import Any
from loguru import logger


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
