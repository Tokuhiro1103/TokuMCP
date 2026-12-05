from src.rag.safety import BLOCKED_WORDS, scan_published_files, scan_text


def kinds(text: str, words=BLOCKED_WORDS) -> list[str]:
    return [f.kind for f in scan_text(text, "x.md", list(words))]


def test_contact_details_are_found():
    assert kinds("Mail me at someone@example.com") == ["email"]
    assert kinds("Call +61 412 345 678") == ["phone"]


def test_secret_like_strings_are_found():
    assert "secret" in kinds("key: sk-ant-abcdefghijklmnop")
    assert "secret" in kinds("AKIAABCDEFGHIJKLMNOP")
    assert "secret" in kinds("token: " + "aZ3x9Qp2Lm7Rt5Vb8Nc4Kd6Wf1Gh0Js2Yu4Ei6Oo8")  # long random string


def test_long_url_paths_are_not_secrets():
    assert kinds('"github_url": "https://github.com/Someone/Job_Application_Tracker_Sub_Repository"') == []


def test_blocked_words_are_found_as_whole_words_only():
    assert set(kinds("He is on a 485 visa.")) == {"word"}  # "485 visa" and "visa"
    assert kinds("He likes to visualise data.") == []  # "visa" inside a word
    assert kinds("将来は帰国する予定") == ["word"]  # Japanese: no word boundaries


def test_local_words_are_used():
    assert kinds("Built a tool for AcmeCorp.", words=["AcmeCorp"]) == ["word"]


def test_ordinary_text_passes():
    assert kinds("Toku graduated in 2016 - 2020 and scored IELTS 6.5. IP address handling.") == []


def test_published_files_are_clean():
    """The real documents: same check as ingest.py runs before building the index."""
    assert scan_published_files() == []
