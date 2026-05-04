import yaml
from pathlib import Path


def test_filing_rules_loads():
    """Test that filing-rules.yaml can be loaded and has main sections."""
    repo_root = Path(__file__).parents[1]
    data = yaml.safe_load((repo_root / "config" / "filing-rules.yaml").read_text(encoding="utf-8"))
    assert "products" in data
    assert "keyword_rules" in data
    assert "extension_rules" in data
    assert "folder_templates" in data


def test_all_products_have_required_fields():
    """Test that all products have name, aliases, and folder_template."""
    repo_root = Path(__file__).parents[1]
    data = yaml.safe_load((repo_root / "config" / "filing-rules.yaml").read_text(encoding="utf-8"))
    for product in data["products"]:
        assert "name" in product, f"Product missing name: {product}"
        assert "aliases" in product, f"Product {product.get('name')} missing aliases"
        assert "folder_template" in product, f"Product {product.get('name')} missing folder_template"


def test_product_names_match_dropbox_folders():
    """S2-T3: canonical product names must match the real Dropbox folders."""
    repo_root = Path(__file__).parents[1]
    data = yaml.safe_load((repo_root / "config" / "filing-rules.yaml").read_text(encoding="utf-8"))
    product_names = {product["name"] for product in data["products"]}

    assert "10 port - 200 watt" in product_names
    assert "Charge station_LVSUN" in product_names
    assert "Table Stand IPAD Mini and Idynamo" in product_names
    assert "10 port 200 watt" not in product_names
    assert "Charge station LVSUN" not in product_names
    assert "Table Stand IPAD Mini" not in product_names


def test_keyword_rules_have_required_fields():
    """Test that all keyword rules have keywords, subfolder, and confidence."""
    repo_root = Path(__file__).parents[1]
    data = yaml.safe_load((repo_root / "config" / "filing-rules.yaml").read_text(encoding="utf-8"))
    for rule in data["keyword_rules"]:
        assert "keywords" in rule, f"keyword_rule missing keywords: {rule}"
        assert "subfolder" in rule, f"keyword_rule missing subfolder: {rule}"
        assert "confidence" in rule, f"keyword_rule missing confidence: {rule}"


def test_extension_rules_have_required_fields():
    """Test that all extension rules have extensions, subfolder, and confidence."""
    repo_root = Path(__file__).parents[1]
    data = yaml.safe_load((repo_root / "config" / "filing-rules.yaml").read_text(encoding="utf-8"))
    for rule in data["extension_rules"]:
        assert "extensions" in rule, f"extension_rule missing extensions: {rule}"
        assert "subfolder" in rule, f"extension_rule missing subfolder: {rule}"
        assert "confidence" in rule, f"extension_rule missing confidence: {rule}"
