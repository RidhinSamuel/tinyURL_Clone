"""Tests for TINY-122: target URL validation."""

import pytest

from app.services.url_validation import InvalidTargetUrl, validate_target_url

BASE_URL = "https://tiny.example"

# U+0000 to U+001F, and U+007F to U+009F
CONTROL_CHARACTERS = [chr(n) for n in [*range(0x20), *range(0x7F, 0xA0)]]


def url_with_length(length):
    start = "https://example.com/"
    return start + "a" * (length - len(start))


def is_accepted(url):
    try:
        validate_target_url(url, BASE_URL)
    except InvalidTargetUrl:
        return False
    return True


@pytest.mark.parametrize(
    "url",
    [
        "http://example.com",
        "https://example.com/some/long/path?x=1&y=two#part",
        "https://example.com:8443/path",
        "HTTPS://Example.com/A",
    ],
)
def test_normal_url_is_returned_unchanged(url):
    """AC1"""
    assert validate_target_url(url, BASE_URL) == url


@pytest.mark.parametrize(
    "url",
    [
        "javascript:alert(1)",
        "JavaScript:alert(1)",
        "javascript://example.com/%0Aalert(1)",
        "ftp://example.com/file",
        "data:text/html,hello",
        "file:///etc/passwd",
        "file://example.com/file",
        "httpx://example.com/",
        "example.com/path",
        "//example.com/path",
    ],
)
def test_other_schemes_and_missing_schemes_are_refused(url):
    """AC2"""
    with pytest.raises(InvalidTargetUrl):
        validate_target_url(url, BASE_URL)


@pytest.mark.parametrize(
    "url",
    [
        pytest.param("", id="empty string"),
        "https://",
        "https:///path",
        "https://?x=1",
        "https://:8443/path",
    ],
)
def test_url_without_a_host_is_refused(url):
    """AC3"""
    with pytest.raises(InvalidTargetUrl):
        validate_target_url(url, BASE_URL)


def test_url_with_2048_characters_is_accepted():
    """AC4"""
    url = url_with_length(2048)

    assert validate_target_url(url, BASE_URL) == url


def test_url_with_2049_characters_is_refused():
    """AC4"""
    url = url_with_length(2049)

    with pytest.raises(InvalidTargetUrl):
        validate_target_url(url, BASE_URL)


@pytest.mark.parametrize(
    "url",
    [
        pytest.param("\thttps://example.com/", id="tab at the start"),
        pytest.param("\nhttps://example.com/", id="newline at the start"),
        pytest.param("https://example.com/\t", id="tab at the end"),
        pytest.param("https://example.com/\n", id="newline at the end"),
        pytest.param("https://exam\nple.com/", id="newline in the host"),
        pytest.param("ht\ttps://example.com/", id="tab in the scheme"),
        pytest.param("https://example.com/\x00", id="zero byte"),
    ],
)
def test_url_with_a_control_character_is_refused(url):
    """AC5"""
    with pytest.raises(InvalidTargetUrl):
        validate_target_url(url, BASE_URL)


def test_every_control_character_is_refused():
    """AC5: the whole range from the interface contract"""
    wrongly_accepted = [
        f"U+{ord(character):04X}"
        for character in CONTROL_CHARACTERS
        if is_accepted(f"https://example.com/a{character}b")
    ]

    assert wrongly_accepted == []


@pytest.mark.parametrize(
    "url",
    [
        "https://user@example.com/",
        "https://user:secret@example.com/",
        "https://example.com@other.example/",
    ],
)
def test_url_with_credentials_is_refused(url):
    """AC6"""
    with pytest.raises(InvalidTargetUrl):
        validate_target_url(url, BASE_URL)


def test_at_sign_in_the_path_is_accepted():
    """AC6"""
    url = "https://example.com/@user"

    assert validate_target_url(url, BASE_URL) == url


@pytest.mark.parametrize("port", ["", ":443", ":3000"])
@pytest.mark.parametrize(
    "host",
    [
        "tiny.example",
        "TINY.Example",
        "www.tiny.example",
        "tiny.example.",
    ],
)
def test_own_domain_is_refused(host, port):
    """AC7"""
    with pytest.raises(InvalidTargetUrl):
        validate_target_url(f"https://{host}{port}/x", BASE_URL)


def test_own_domain_is_refused_when_only_the_port_differs():
    """AC7, and the localhost example in the interface contract"""
    with pytest.raises(InvalidTargetUrl):
        validate_target_url("http://localhost:3000/x", "http://localhost:8000")


@pytest.mark.parametrize("host", ["nottiny.example", "tiny.example.com"])
def test_similar_domain_is_accepted(host):
    """AC8"""
    url = f"https://{host}/x"

    assert validate_target_url(url, BASE_URL) == url


@pytest.mark.parametrize(
    "url",
    [
        pytest.param("http://[::1", id="bracket not closed"),
        pytest.param("https://example.com:99999", id="impossible port"),
    ],
)
def test_malformed_address_is_refused_with_our_own_exception(url):
    """AC9: a plain ValueError does not pass this test."""
    with pytest.raises(InvalidTargetUrl):
        validate_target_url(url, BASE_URL)


def test_invalid_target_url_is_a_value_error():
    """Interface contract"""
    assert issubclass(InvalidTargetUrl, ValueError)


def test_error_has_a_message():
    """Interface contract: the message says which rule failed."""
    with pytest.raises(InvalidTargetUrl) as error:
        validate_target_url("ftp://example.com/file", BASE_URL)

    assert str(error.value) != ""
