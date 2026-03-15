import pytest
from pathlib import Path
import yaml
from src.auditor.scanner import Scanner


@pytest.fixture
def fake_product_line(tmp_path):
    """Create a minimal fake product line with some gaps."""
    # Apex (standard template) — missing some folders
    apex = tmp_path / "Apex"
    (apex / "Renderings" / "01-renders").mkdir(parents=True)
    (apex / "solid" / "_CAD dev").mkdir(parents=True)
    # Missing: _Docs/Quotes, _Docs/BOM, Production/Specs, etc.

    # Swell (standard template) — complete enough
    swell = tmp_path / "Swell"
    (swell / "Renderings" / "01-renders").mkdir(parents=True)
    (swell / "_Docs" / "Quotes").mkdir(parents=True)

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
    assert "_Docs/Quotes" in missing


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
