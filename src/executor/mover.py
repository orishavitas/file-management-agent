import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
from loguru import logger


class Mover:
    """
    Moves a file from source to the correct product subfolder.
    Writes a JSONL log entry for every attempted move.
    Never raises — failed moves are logged and return None.
    """

    def __init__(self, product_line_path: str, log_path: str, dry_run: bool = False) -> None:
        self.product_line = Path(product_line_path)
        self.log_path = Path(log_path)
        self.dry_run = dry_run

    def move(
        self,
        source_path: str,
        product: str,
        subfolder: str,
        source_rule: Optional[str] = None,
    ) -> Optional[str]:
        """
        Move source_path into product_line/product/subfolder/.
        Returns destination path on success, None on failure.
        """
        src = Path(source_path)
        dest_dir = self.product_line / product / subfolder
        dest = dest_dir / src.name

        if self.dry_run:
            logger.info(f"[DRY RUN] Would move: {src} → {dest}")
            return str(dest)

        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            self._log(source_path, str(dest), product, subfolder, "executed", source_rule=source_rule)
            logger.info(f"Moved: {src.name} → {product}/{subfolder}/")
            return str(dest)
        except Exception as exc:
            logger.error(f"Failed to move {src.name}: {exc}")
            self._log(
                source_path,
                str(dest),
                product,
                subfolder,
                "failed",
                error=str(exc),
                source_rule=source_rule,
            )
            return None

    def move_to_path(
        self,
        source_path: str,
        dest_path: str,
        product: str,
        subfolder: str,
        source_rule: Optional[str] = None,
    ) -> Optional[str]:
        """Move source_path to an already resolved destination under product_line_path."""
        src = Path(source_path)
        dest = Path(dest_path)
        dest_dir = dest.parent

        if not self._is_under_product_line(dest):
            logger.error(f"Refusing destination outside product line: {dest}")
            self._log(
                source_path,
                str(dest),
                product,
                subfolder,
                "failed",
                error="Destination outside product line",
                source_rule=source_rule,
            )
            return None

        if self.dry_run:
            logger.info(f"[DRY RUN] Would move: {src} â†’ {dest}")
            return str(dest)

        try:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.move(str(src), str(dest))
            self._log(source_path, str(dest), product, subfolder, "executed", source_rule=source_rule)
            logger.info(f"Moved: {src.name} â†’ {dest}")
            return str(dest)
        except Exception as exc:
            logger.error(f"Failed to move {src.name}: {exc}")
            self._log(
                source_path,
                str(dest),
                product,
                subfolder,
                "failed",
                error=str(exc),
                source_rule=source_rule,
            )
            return None

    def _is_under_product_line(self, path: Path) -> bool:
        try:
            path.resolve().relative_to(self.product_line.resolve())
            return True
        except ValueError:
            return False

    def _log(
        self,
        source: str,
        dest: str,
        product: str,
        subfolder: str,
        status: str,
        error: str = "",
        source_rule: Optional[str] = None,
    ) -> None:
        """Append one JSON line to moves.jsonl."""
        self.log_path.parent.mkdir(parents=True, exist_ok=True)
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "source": source,
            "dest": dest,
            "product": product,
            "subfolder": subfolder,
            "status": status,
        }
        if source_rule:
            entry["source_rule"] = source_rule
        if error:
            entry["error"] = error
        with self.log_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
