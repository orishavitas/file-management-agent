from pathlib import Path

from scripts.typo_sweep import collect_renames, normalize_name, run_sweep


SOP_PATH = str(Path(__file__).parents[1] / "config" / "structure-sop.yaml")


def test_dry_run_touches_nothing(tmp_path):
    folder = tmp_path / "Apex" / "Grafics for renders"
    folder.mkdir(parents=True)

    result = run_sweep(str(tmp_path), SOP_PATH)

    assert result.planned == 1
    assert result.renamed == 0
    assert folder.exists()
    assert not (tmp_path / "Apex" / "Graphics for renders").exists()


def test_live_run_renames_typo_folder(tmp_path):
    folder = tmp_path / "Apex" / "Grafics for renders"
    folder.mkdir(parents=True)

    result = run_sweep(str(tmp_path), SOP_PATH, dry_run=False)

    assert result.renamed == 1
    assert not folder.exists()
    assert (tmp_path / "Apex" / "Graphics for renders").exists()


def test_live_run_strips_bidi_marks(tmp_path):
    folder = tmp_path / "Apex" / "Renderings\u200e"
    folder.mkdir(parents=True)

    result = run_sweep(str(tmp_path), SOP_PATH, dry_run=False)

    assert result.renamed == 1
    assert not folder.exists()
    assert (tmp_path / "Apex" / "Renderings").exists()


def test_trailing_whitespace_is_stripped_by_name_normalizer():
    sop = {
        "typo_rewrites": {},
        "naming": {
            "strip_chars": [],
            "trim_trailing_whitespace": True,
        },
    }

    assert normalize_name("Renderings  ", sop) == "Renderings"


def test_collect_renames_sorts_deepest_first(tmp_path):
    child = tmp_path / "Apex" / "Grafics" / "Tamplates"
    child.mkdir(parents=True)

    plans = collect_renames(str(tmp_path), SOP_PATH)

    assert plans[0].source.name == "Tamplates"
    assert plans[1].source.name == "Grafics"
