from launchpad_scanner.metadata import (
    match_installed_app_metadata,
    normalize_app_name,
)


def test_normalize_app_name_ignores_architecture_suffix():
    assert normalize_app_name("Example App (x64)") == normalize_app_name("Example App")


def test_metadata_match_requires_exact_normalized_display_name():
    records = [
        {"display_name": "Discord (x64)", "publisher": "Discord Inc."},
        {"display_name": "Discord Canary", "publisher": "Discord Inc."},
    ]
    match = match_installed_app_metadata("Discord", records)
    assert match["display_name"] == "Discord (x64)"
    assert match["publisher"] == "Discord Inc."


def test_metadata_match_does_not_guess_similar_products():
    records = [{"display_name": "Discord Canary", "publisher": "Discord Inc."}]
    assert match_installed_app_metadata("Discord", records) == {}


def test_metadata_match_handles_empty_title():
    assert match_installed_app_metadata("", [{"display_name": "Discord"}]) == {}
