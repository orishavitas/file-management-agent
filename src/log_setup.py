import sys
from pathlib import Path
from loguru import logger


def setup_logging(log_dir: str = "logs") -> None:
    """Configure loguru: JSON file sink + colored terminal sink."""
    Path(log_dir).mkdir(parents=True, exist_ok=True)

    logger.remove()  # Remove default handler

    # Terminal: human-readable, colored
    logger.add(
        sys.stderr,
        format="<green>{time:HH:mm:ss}</green> | <level>{level: <8}</level> | {message}",
        level="INFO",
        colorize=True,
    )

    # File: JSON, rotated, retained 30 days
    logger.add(
        Path(log_dir) / "agent.log",
        rotation="10 MB",
        retention="30 days",
        serialize=True,
        level="DEBUG",
    )
