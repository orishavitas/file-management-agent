from dataclasses import dataclass, field
from typing import Optional


@dataclass
class ClassificationResult:
    """Result of classifying a single file."""
    source_path: str
    product: Optional[str]          # None = no match found
    subfolder: Optional[str]        # Destination subfolder within product folder
    dest_path: Optional[str]        # Full absolute destination path
    confidence: str                 # HIGH | MEDIUM | LOW
    source_rule: str                # Which rule fired (for logging)
    candidates: list[str] = field(default_factory=list)  # Top candidates when LOW
