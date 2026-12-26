from launchpad_scanner.categorizer import categorize_app


def test_known_apps_are_categorized_by_product_name():
    cases = {
        "Google Chrome": "Browsers", "Mozilla Firefox": "Browsers",
        "Visual Studio Code": "Development", "GitHub Desktop": "Development",
        "Discord": "Communication", "Telegram Desktop": "Communication",
        "Spotify": "Media", "VLC media player": "Media",
        "Microsoft Word": "Productivity", "Notion": "Productivity",
        "7-Zip File Manager": "Utilities", "Microsoft PowerToys": "Utilities",
    }
    for title, expected in cases.items():
        assert categorize_app(title) == expected


def test_unknown_apps_use_other_fallback():
    assert categorize_app("A Completely Unknown Application") == "Other"


def test_custom_fallback_is_used_for_unknown_apps():
    assert categorize_app("A Completely Unknown Application", fallback="My Apps") == "My Apps"


def test_folder_hint_can_categorize_unknown_shortcut():
    path = r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\Development\Unknown Editor.lnk"
    assert categorize_app("Unknown Editor", path) == "Development"


def test_specific_matching_does_not_match_inside_larger_words():
    assert categorize_app("Discordian Notes") == "Other"
    assert categorize_app("My Word Processor") == "Other"

def test_metadata_executable_can_improve_category_detection():
    metadata = {
        "display_name": "A Browser Shortcut",
        "display_icon": r"C:\\Program Files\\Mozilla Firefox\\firefox.exe,0",
        "publisher": "Mozilla",
    }
    assert categorize_app("A Browser Shortcut", metadata=metadata) == "Browsers"


def test_metadata_does_not_override_unknown_fallback_without_known_signals():
    metadata = {"display_name": "A Completely Unknown Application", "publisher": "Unknown Vendor"}
    assert categorize_app("A Completely Unknown Application", fallback="Other", metadata=metadata) == "Other"
