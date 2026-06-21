import pytest
from app.utils.validation import parse_creator_input

def test_parse_linkedin():
    platform, handle, url = parse_creator_input("https://www.linkedin.com/in/john-doe")
    assert platform == "linkedin"
    assert handle == "john-doe"
    assert url == "https://www.linkedin.com/in/john-doe"

def test_parse_twitter():
    platform, handle, url = parse_creator_input("https://x.com/jack")
    assert platform == "twitter"
    assert handle == "jack"
    assert url == "https://x.com/jack"

def test_parse_twitter_handle():
    platform, handle, url = parse_creator_input("@elonmusk")
    assert platform == "twitter"
    assert handle == "elonmusk"
    assert url == "https://x.com/elonmusk"

def test_parse_newsletter():
    platform, handle, url = parse_creator_input("https://lenny.substack.com")
    assert platform == "newsletter"
    assert handle == "lenny"
    assert url == "https://lenny.substack.com"

def test_invalid_input():
    with pytest.raises(ValueError):
        parse_creator_input("not-a-valid-input")
