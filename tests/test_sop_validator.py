from argparse import Namespace
from datetime import date
from pathlib import Path

import agent
from src.auditor.sop_validator import SOPValidator


def _sop_path() -> str:
    return str(Path(__file__).parents[1] / "config" / "structure-sop.yaml")


def _sku(base: Path) -> Path:
    sku = base / "Apex" / "Apex iPad pro 11 - M4 2024 (11PAPX4B)"
    sku.mkdir(parents=True)
    return sku


def _rules_by_id(product_line: Path) -> dict[str, list[str]]:
    validator = SOPValidator(str(product_line), _sop_path())
    rules: dict[str, list[str]] = {}
    for violation in validator.validate():
        rules.setdefault(violation.rule, []).append(violation.path)
    return rules


def test_sop_validator_flags_file_at_product_root(tmp_path):
    product = tmp_path / "Apex"
    product.mkdir()
    (product / "loose.pdf").write_text("x", encoding="utf-8")

    rules = _rules_by_id(tmp_path)

    assert rules["file-at-product-root"] == ["Apex/loose.pdf"]


def test_sop_validator_flags_missing_template_folders(tmp_path):
    sku = _sku(tmp_path)
    (sku / "Production").mkdir()

    rules = _rules_by_id(tmp_path)

    assert "missing-template-folder" in rules
    assert "Apex/Apex iPad pro 11 - M4 2024 (11PAPX4B)/Renderings" in rules["missing-template-folder"]


def test_sop_validator_flags_forbidden_substring(tmp_path):
    product = tmp_path / "Apex"
    (product / "New folder").mkdir(parents=True)

    rules = _rules_by_id(tmp_path)

    assert rules["forbidden-substring"] == ["Apex/New folder"]


def test_sop_validator_flags_trailing_whitespace(tmp_path):
    validator = SOPValidator(str(tmp_path), _sop_path())
    bad_path = tmp_path / "Apex" / "Renderings "

    violations = validator._validate_name("Apex", bad_path, bad_path)

    assert [v.path for v in violations if v.rule == "trailing-whitespace"] == ["Apex/Renderings "]


def test_sop_validator_flags_typo_in_name(tmp_path):
    product = tmp_path / "Apex"
    (product / "Grafics for renders").mkdir(parents=True)

    rules = _rules_by_id(tmp_path)

    assert rules["typo-in-name"] == ["Apex/Grafics for renders"]


def test_cmd_audit_sop_writes_combined_report(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(Path(__file__).parents[1])
    monkeypatch.setenv("AGENT_DOWNLOADS_PATH", str(tmp_path / "downloads"))
    monkeypatch.setenv("AGENT_PRODUCT_LINE_PATH", str(tmp_path / "product-line"))
    monkeypatch.setenv("AGENT_STAGING_PATH", str(tmp_path / "staging"))
    monkeypatch.setenv("AGENT_DB_PATH", str(tmp_path / "queue.db"))
    monkeypatch.setenv("AGENT_LOG_PATH", str(tmp_path / "moves.jsonl"))
    monkeypatch.setenv("AGENT_GMAIL_CREDENTIALS_PATH", str(tmp_path / "gmail_credentials.json"))
    monkeypatch.setenv("AGENT_GMAIL_TOKEN_PATH", str(tmp_path / "gmail_token.json"))

    product = tmp_path / "product-line" / "Apex"
    product.mkdir(parents=True)
    (product / "loose.pdf").write_text("x", encoding="utf-8")

    agent.cmd_audit(Namespace(sop=True))

    output = capsys.readouterr().out
    assert "SOP violations:" in output
    assert (Path("reports") / f"sop_audit_{date.today().isoformat()}.md").exists()
