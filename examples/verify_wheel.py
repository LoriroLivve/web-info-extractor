"""Check an installed web-info-extractor wheel without network access."""

import web_info_extractor
from web_info_extractor import parse_html

HTML = """
<html>
  <head><title>  Example Page  </title></head>
  <body>
    <a href="/docs">Docs</a>
    <a href="https://example.com/about#team">About</a>
    <a href="/docs">Docs again</a>
    <a href="mailto:hi@example.com">Mail</a>
  </body>
</html>
"""

print("Imported from:", web_info_extractor.__file__)
title, links = parse_html(HTML, "https://example.com/")
print("Title:", title)
print("Links:", links)
assert title == "Example Page"
assert links == ["https://example.com/docs", "https://example.com/about"]
print("Wheel verification passed")
