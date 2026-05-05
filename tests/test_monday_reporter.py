from argparse import Namespace
from datetime import date
from pathlib import Path

import agent
from src.auditor.sop_validator import Violation
from src.reporter.monday_reporter import MondayReporter


def _violation(severity: str = "error") -> Violation:
    return Violation(
        severity=severity,
        product="Apex",
        path="Apex/loose.pdf",
        rule="file-at-product-root",
        message="File is directly under the product folder root.",
        auto_fixable=False,
    )


def test_monday_reporter_builds_expected_payload():
    reporter = MondayReporter(search=lambda **_: [], create_item=lambda **_: None)

    payload = reporter.build_item_payload(_violation())

    assert payload["board_id"] == "18408420731"
    assert payload["group_id"] == "group_mm2d18h7"
    assert payload["item_name"] == (
        "[SOP] Apex: file-at-product-root - File is directly under the product folder root."
    )
    assert payload["column_values"] == {
        "text_mm2cmqtw": "sop-validator",
        "text_mm2cwhna": "file-management-agent",
        "long_text_mm2c6k5q": (
            "File is directly under the product folder root.\n\nPath: Apex/loose.pdf"
        ),
        "status": "Active",
    }


def test_monday_reporter_posts_error_violations_only():
    created: list[dict] = []
    searches: list[str] = []

    def search(**kwargs):
        searches.append(kwargs["query"])
        return []

    def create_item(**kwargs):
        created.append(kwargs)

    reporter = MondayReporter(search=search, create_item=create_item)
    result = reporter.post_violations([_violation(), _violation("warning")])

    assert result.created == 1
    assert result.skipped == 0
    assert len(created) == 1
    assert searches == ["[SOP] Apex: file-at-product-root Apex/loose.pdf"]


def test_monday_reporter_skips_existing_item_with_same_path():
    created: list[dict] = []
    reporter = MondayReporter(
        search=lambda **_: [{"name": "[SOP] Apex", "path": "Apex/loose.pdf"}],
        create_item=lambda **kwargs: created.append(kwargs),
    )

    result = reporter.post_violations([_violation()])

    assert result.created == 0
    assert result.skipped == 1
    assert created == []


def test_cmd_audit_sop_post_monday_uses_reporter(tmp_path, monkeypatch, capsys):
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

    class StubReporter:
        def post_violations(self, violations):
            assert [v.path for v in violations if v.severity == "error"] == ["Apex/loose.pdf"]
            return type("Result", (), {"created": 1, "skipped": 0})()

    monkeypatch.setattr(
        "src.reporter.monday_reporter.default_monday_reporter",
        lambda: StubReporter(),
    )

    agent.cmd_audit(Namespace(sop=True, post_monday=True))

    output = capsys.readouterr().out
    assert "Monday SOP items: 1 created, 0 skipped" in output
    assert (Path("reports") / f"sop_audit_{date.today().isoformat()}.md").exists()
