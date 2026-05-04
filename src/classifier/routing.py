from dataclasses import dataclass
from pathlib import Path
import re


SKU_RE = re.compile(r"[0-9]{2,3}[A-Z]{2,6}[0-9A-Z]{0,4}")
LANDING_SUBFOLDER = "_common/_inbox"


@dataclass(frozen=True)
class RouteDecision:
    dest_path: str
    subfolder: str
    sku_code: str | None = None


def extract_sku_code(filename: str) -> str | None:
    match = SKU_RE.search(filename.upper())
    return match.group(0) if match else None


def build_route(
    product_line_path: str,
    product: str,
    source_path: str,
    matched_subfolder: str | None,
    confidence: str,
) -> RouteDecision:
    filename = Path(source_path).name
    product_line = Path(product_line_path)
    sku_code = extract_sku_code(filename)

    if sku_code and matched_subfolder and confidence == "HIGH":
        sku_folder = _find_sku_folder(product_line / product, sku_code)
        if sku_folder is not None:
            return RouteDecision(
                dest_path=str(sku_folder / matched_subfolder / filename),
                subfolder=matched_subfolder,
                sku_code=sku_code,
            )

    return RouteDecision(
        dest_path=str(product_line / LANDING_SUBFOLDER / filename),
        subfolder=LANDING_SUBFOLDER,
        sku_code=sku_code,
    )


def _find_sku_folder(product_dir: Path, sku_code: str) -> Path | None:
    if not product_dir.exists():
        return None
    matches = [
        path for path in product_dir.iterdir()
        if path.is_dir() and sku_code.upper() in path.name.upper()
    ]
    if len(matches) == 1:
        return matches[0]
    return None
