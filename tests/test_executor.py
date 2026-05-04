import json
import pytest
from pathlib import Path
from src.executor.mover import Mover


@pytest.fixture
def tmp_env(tmp_path):
    src_file = tmp_path / "apex_render.png"
    src_file.write_text("fake image content")
    product_line = tmp_path / "product_line"
    log_file = tmp_path / "moves.jsonl"
    return {
        "src_file": src_file,
        "product_line": product_line,
        "log_file": log_file,
        "tmp_path": tmp_path,
    }


def test_move_creates_destination_dir(tmp_env):
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=False,
    )
    dest = mover.move(
        source_path=str(tmp_env["src_file"]),
        product="Apex",
        subfolder="Renderings/01-renders",
    )
    assert Path(dest).exists()
    expected_dir = tmp_env["product_line"] / "Apex" / "Renderings" / "01-renders"
    assert expected_dir.exists()


def test_move_writes_log_entry(tmp_env):
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=False,
    )
    mover.move(
        str(tmp_env["src_file"]),
        "Apex",
        "Renderings/01-renders",
        source_rule="keyword:render",
    )
    log_lines = tmp_env["log_file"].read_text().strip().splitlines()
    assert len(log_lines) == 1
    entry = json.loads(log_lines[0])
    assert entry["product"] == "Apex"
    assert entry["status"] == "executed"
    assert entry["source_rule"] == "keyword:render"


def test_dry_run_does_not_move(tmp_env):
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=True,
    )
    mover.move(str(tmp_env["src_file"]), "Apex", "Renderings/01-renders")
    assert tmp_env["src_file"].exists()  # Not moved
    assert not tmp_env["log_file"].exists()  # Not logged


def test_move_locked_file_logs_failure(tmp_env, monkeypatch):
    import shutil
    def fail_move(src, dst):
        raise PermissionError("File locked")
    monkeypatch.setattr(shutil, "move", fail_move)
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=False,
    )
    result = mover.move(
        str(tmp_env["src_file"]),
        "Apex",
        "Renderings/01-renders",
        source_rule="keyword:render",
    )
    assert result is None
    entry = json.loads(tmp_env["log_file"].read_text().strip())
    assert entry["status"] == "failed"
    assert entry["source_rule"] == "keyword:render"


def test_move_to_path_honors_common_inbox_destination(tmp_env):
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=False,
    )
    dest = tmp_env["product_line"] / "_common" / "_inbox" / tmp_env["src_file"].name

    result = mover.move_to_path(
        str(tmp_env["src_file"]),
        str(dest),
        "Apex",
        "_common/_inbox",
        source_rule="keyword:render",
    )

    assert result == str(dest)
    assert dest.exists()
    entry = json.loads(tmp_env["log_file"].read_text().strip())
    assert entry["subfolder"] == "_common/_inbox"


def test_move_to_path_rejects_destination_outside_product_line(tmp_env):
    mover = Mover(
        product_line_path=str(tmp_env["product_line"]),
        log_path=str(tmp_env["log_file"]),
        dry_run=False,
    )
    dest = tmp_env["tmp_path"] / "outside" / tmp_env["src_file"].name

    result = mover.move_to_path(
        str(tmp_env["src_file"]),
        str(dest),
        "Apex",
        "_common/_inbox",
    )

    assert result is None
    assert tmp_env["src_file"].exists()
    assert not dest.exists()
