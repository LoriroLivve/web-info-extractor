from unittest.mock import Mock

import pytest
import requests

from web_info_extractor import (
    DEFAULT_TIMEOUT,
    FetchError,
    WebInfoExtractor,
    main,
)
import web_info_extractor as module


def make_response(text="", url="", raise_error=None):
    response = Mock()
    response.text = text
    response.url = url
    if raise_error is None:
        response.raise_for_status.return_value = None
    else:
        response.raise_for_status.side_effect = raise_error
    return response


def test_successful_fetch_resolves_links_against_redirected_url(monkeypatch):
    response = make_response(
        text='<html><head><title>Redirected</title></head><body><a href="/docs">Docs</a></body></html>',
        url="https://redirect.example/final/page.html",
    )
    get = Mock(return_value=response)
    monkeypatch.setattr(module.requests, "get", get)

    title, links = WebInfoExtractor().extract("https://start.example/original")

    assert title == "Redirected"
    assert links == ["https://redirect.example/docs"]
    get.assert_called_once_with(
        "https://start.example/original",
        timeout=DEFAULT_TIMEOUT,
    )


def test_http_404_raises_fetch_error_with_original_cause(monkeypatch):
    original = requests.HTTPError("404 Not Found")

    def fake_get(url, timeout):
        return make_response(url="https://example.com/missing", raise_error=original)

    monkeypatch.setattr(module.requests, "get", fake_get)

    with pytest.raises(FetchError) as exc_info:
        WebInfoExtractor().extract("https://example.com/missing")

    assert isinstance(exc_info.value.__cause__, requests.HTTPError)
    assert exc_info.value.__cause__ is original


@pytest.mark.parametrize(
    "network_error",
    [
        requests.Timeout("timed out"),
        requests.ConnectionError("connection failed"),
    ],
)
def test_network_request_errors_raise_fetch_error(monkeypatch, network_error):
    def fake_get(url, timeout):
        raise network_error

    monkeypatch.setattr(module.requests, "get", fake_get)

    with pytest.raises(FetchError) as exc_info:
        WebInfoExtractor().extract("https://example.com/")

    assert exc_info.value.__cause__ is network_error


def test_main_success(monkeypatch, capsys):
    response = make_response(
        text='<html><head><title>Example Page</title></head><body><a href="/docs">Docs</a></body></html>',
        url="https://example.com/",
    )
    monkeypatch.setattr(module.requests, "get", Mock(return_value=response))
    monkeypatch.setattr(
        module.sys,
        "argv",
        ["web-info-extractor", "https://example.com/"],
    )

    status = main()

    captured = capsys.readouterr()
    assert status == 0
    assert captured.out == (
        "Title: Example Page\n"
        "Links: 1\n"
        "- https://example.com/docs\n"
    )
    assert captured.err == ""


def test_main_failure_prints_error(monkeypatch, capsys):
    original = requests.HTTPError("404 Not Found")

    def fake_get(url, timeout):
        return make_response(url=url, raise_error=original)

    monkeypatch.setattr(module.requests, "get", fake_get)
    monkeypatch.setattr(
        module.sys,
        "argv",
        ["web-info-extractor", "https://example.com/missing"],
    )

    status = main()

    captured = capsys.readouterr()
    assert status == 1
    assert captured.out == ""
    assert "Error:" in captured.err
