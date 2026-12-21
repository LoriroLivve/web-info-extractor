import pytest

from web_info_extractor import parse_html


SAMPLE_HTML = """\
<!doctype html>
<html>
  <head><title>Example Page</title></head>
  <body>
    <a href="/docs">Documentation</a>
    <a href="https://example.com/about">About</a>
    <a href="/docs">Documentation</a>
  </body>
</html>
"""


def test_assignment_sample_page():
    title, links = parse_html(SAMPLE_HTML, "https://example.com/")

    assert title == "Example Page"
    assert links == [
        "https://example.com/docs",
        "https://example.com/about",
    ]


@pytest.mark.parametrize(
    ("html", "expected_title"),
    [
        ("<html><body>No title</body></html>", ""),
        ("<html><head><title>   Example Page   </title></head></html>", "Example Page"),
    ],
)
def test_missing_or_whitespace_title(html, expected_title):
    title, links = parse_html(html, "https://example.com/")

    assert title == expected_title
    assert links == []


def test_no_valid_links():
    html = """
    <html>
      <body>
        <a href="mailto:test@example.com">Email</a>
        <a href="javascript:void(0)">Script</a>
        <a href="#top">Top</a>
        <a href="">Empty</a>
        <a>No href</a>
      </body>
    </html>
    """

    title, links = parse_html(html, "https://example.com/")

    assert title == ""
    assert links == []


def test_relative_links_duplicates_and_fragments():
    html = """
    <html>
      <body>
        <a href="/a">A</a>
        <a href="b.html">B</a>
        <a href="../c">C</a>
        <a href="/a">A duplicate</a>
        <a href="/x#frag">Fragment</a>
        <a href="/x">No fragment</a>
      </body>
    </html>
    """

    title, links = parse_html(html, "https://example.com/dir/page.html")

    assert title == ""
    assert links == [
        "https://example.com/a",
        "https://example.com/dir/b.html",
        "https://example.com/c",
        "https://example.com/x",
    ]
