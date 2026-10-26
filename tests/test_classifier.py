import pytest
from pathlib import Path
from src.classifier.matcher import Matcher


@pytest.fixture
def matcher():
    # Paths resolved from repo root — always run pytest with `uv run pytest` from repo root
    repo_root = Path(__file__).parents[1]
    return Matcher(
        rules_path=str(repo_root / "config" / "filing-rules.yaml"),
    )


def test_cad_file_classified_correctly(matcher):
    result = matcher.classify("/downloads/apex_bracket_v3.sldprt")
    assert result.product == "Apex"
    assert result.subfolder == "Development/Cad files"
    assert result.confidence == "HIGH"


def test_quote_pdf_classified(matcher):
    result = matcher.classify("/downloads/2026-03-15_Hiba_APEX_quote.pdf")
    assert result.product == "Apex"
    assert result.subfolder == "Documents/Incoming/Quotes"
    assert result.confidence == "HIGH"


def test_render_image_classified(matcher):
    result = matcher.classify("/downloads/swell_render_final.png")
    assert result.product == "Swell"
    assert result.subfolder == "Rendering/Renders"


def test_no_product_match_returns_unmatched(matcher):
    result = matcher.classify("/downloads/random_unknown_file.pdf")
    assert result.product is None
    assert result.confidence == "LOW"


def test_ambiguous_multiple_products_is_low_confidence(matcher):
    # A file that matches both "cling" and "cling 2" aliases
    result = matcher.classify("/downloads/cling_cling2_comparison.pdf")
    assert result.confidence == "LOW"


def test_ignored_file_returns_none(matcher):
    result = matcher.classify("/downloads/document.tmp")
    assert result is None


def test_excel_file_to_docs(matcher):
    # Test pure spreadsheet without BOM keyword
    result = matcher.classify("/downloads/apex_inventory_final.xlsx")
    assert result.product == "Apex"
    assert result.subfolder == "Documents/Incoming"


def test_bom_pdf_keyword_overrides_extension(matcher):
    # Keyword 'bom' must take priority over bare extension rule → Production/BOM
    result = matcher.classify("/downloads/apex_bom_v2.pdf")
    assert result.product == "Apex"
    assert result.subfolder == "Production/BOM"
    assert result.confidence == "HIGH"


@pytest.mark.parametrize(
    "filename,expected_product",
    [
        ("10_port_200w_quote.pdf", "10 port - 200 watt"),
        ("charge_station_lvsun_spec.pdf", "Charge station_LVSUN"),
        ("idynamo_manual.pdf", "Table Stand IPAD Mini and Idynamo"),
    ],
)
def test_corrected_dropbox_product_names_classify(matcher, filename, expected_product):
    result = matcher.classify(f"/downloads/{filename}")
    assert result is not None
    assert result.product == expected_product
    assert result.confidence == "HIGH"


def test_dest_path_none_without_product_line_path(matcher):
    # dest_path is intentionally None from classifier — resolved by executor using product_line_path
    result = matcher.classify("/downloads/apex_render_v3.png")
    assert result is not None
    assert result.dest_path is None


def test_default_route_uses_common_inbox(matcher, tmp_path):
    result = matcher.classify(
        "/downloads/apex_quote_2026.pdf",
        product_line_path=str(tmp_path / "product-line"),
    )

    assert result is not None
    assert result.product == "Apex"
    assert result.subfolder == "_common/_inbox"
    assert result.dest_path == str(tmp_path / "product-line" / "_common" / "_inbox" / "apex_quote_2026.pdf")


def test_sku_route_uses_existing_sku_folder_when_unambiguous(matcher, tmp_path):
    sku_dir = tmp_path / "product-line" / "Apex" / "Apex iPad pro 11 - M4 2024 (11PAPX4B)"
    sku_dir.mkdir(parents=True)

    result = matcher.classify(
        "/downloads/datasheet_11PAPX4B.pdf",
        product_line_path=str(tmp_path / "product-line"),
    )

    assert result is not None
    assert result.product == "Apex"
    assert result.subfolder == "Production/Spec Sheet"
    assert result.dest_path == str(sku_dir / "Production" / "Spec Sheet" / "datasheet_11PAPX4B.pdf")
