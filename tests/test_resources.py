from src.config import load_json


def test_profile_resource_data() -> None:
    profile = load_json("profile.json")
    assert profile["name"] == "Toku Sakemi"
