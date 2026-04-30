import yaml

from src.learning.mirror import export_to_yaml, import_from_yaml
from src.learning.store import LearningStore


def test_import_from_yaml_skips_unchanged_entries(tmp_path):
    store = LearningStore(str(tmp_path / "learning.db"))
    store.update_pattern("Apex", "_Docs/Quotes", "keyword:quote", correct=True)
    mirror_path = tmp_path / "learned-rules.yaml"

    export_to_yaml(store, str(mirror_path))

    unchanged = import_from_yaml(store, str(mirror_path))
    assert unchanged == 0

    data = yaml.safe_load(mirror_path.read_text(encoding="utf-8"))
    data["patterns"]["Apex"][0]["correct_count"] = 3
    mirror_path.write_text(yaml.dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")

    changed = import_from_yaml(store, str(mirror_path))
    assert changed == 1
    assert store.get_patterns("Apex")[0]["correct_count"] == 3
