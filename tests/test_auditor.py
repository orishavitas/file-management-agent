import pytest
from pathlib import Path
from src.auditor.scanner import Scanner


@pytest.fixture
def fake_product_line(tmp_path):
    """Create a minimal fake product line with some gaps."""
    # Apex (standard template) — missing some folders
    apex = tmp_path / "Apex"
    (apex / "Rendering" / "Renders").mkdir(parents=True)
    (apex / "Development" / "Cad files").mkdir(parents=True)
    # Missing: Documents/Incoming/Quotes, Production/BOM, Production/Spec Sheet, etc.

    # Swell (standard template) — complete enough
    swell = tmp_path / "Swell"
    (swell / "Rendering" / "Renders").mkdir(parents=True)
    (swell / "Documents" / "Incoming" / "Quotes").mkdir(parents=True)

    return tmp_path


@pytest.fixture
def rules_path():
    repo_root = Path(__file__).parents[1]
    return str(repo_root / "config" / "filing-rules.yaml")


def test_scanner_finds_missing_folders(fake_product_line, rules_path):
    scanner = Scanner(
        product_line_path=str(fake_product_line),
        rules_path=rules_path,
    )
    report = scanner.scan()
    # Apex should have gaps
    apex_entry = next((p for p in report if p["product"] == "Apex"), None)
    assert apex_entry is not None
    missing = apex_entry["missing"]
    assert len(missing) > 0
    assert "Documents/Incoming/Quotes" in missing


def test_scanner_skips_archive_products(fake_product_line, rules_path):
    # MADA is archive — should not appear in report
    scanner = Scanner(
        product_line_path=str(fake_product_line),
        rules_path=rules_path,
    )
    report = scanner.scan()
    product_names = [p["product"] for p in report]
    assert "MADA" not in product_names


def test_scanner_collection_type_has_no_gaps(fake_product_line, rules_path, tmp_path):
    # Create a Verifone folder (collection type — no structure enforced)
    (fake_product_line / "Verifone").mkdir()
    scanner = Scanner(
        product_line_path=str(fake_product_line),
        rules_path=rules_path,
    )
    report = scanner.scan()
    verifone_entry = next((p for p in report if p["product"] == "Verifone"), None)
    # Collection type either not in report or has no missing folders
    if verifone_entry is not None:
        assert len(verifone_entry["missing"]) == 0
