import argparse
import sys
from urllib.parse import urldefrag, urljoin, urlsplit

import requests
from bs4 import BeautifulSoup

DEFAULT_TIMEOUT = 10


class FetchError(Exception):
    """Raised when a page cannot be fetched successfully."""


def parse_html(html: str, base_url: str) -> tuple[str, list[str]]:
    """Extract the page title and unique absolute HTTP(S) links."""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text().strip() if soup.title else ""
    links: list[str] = []
    seen: set[str] = set()

    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or href.startswith("#"):
            continue

        link, _ = urldefrag(urljoin(base_url, href))
        if urlsplit(link).scheme.lower() not in {"http", "https"}:
            continue
        if link not in seen:
            seen.add(link)
            links.append(link)

    return title, links


class WebInfoExtractor:
    """Fetch web pages and extract their title and links."""

    def __init__(self, timeout: float = DEFAULT_TIMEOUT) -> None:
        self.timeout = timeout

    def extract(self, url: str) -> tuple[str, list[str]]:
        """Fetch a URL and return its title and unique links."""
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise FetchError(f"Failed to fetch {url}: {exc}") from exc

        return parse_html(response.text, response.url)


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="web-info-extractor", description="Extract a page title and links."
    )
    parser.add_argument("url", help="URL of the page to inspect")
    args = parser.parse_args()

    try:
        title, links = WebInfoExtractor().extract(args.url)
    except FetchError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    print(f"Title: {title}")
    print(f"Links: {len(links)}")
    for link in links:
        print(f"- {link}")
    return 0
