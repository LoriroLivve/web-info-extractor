# AGENTS.md

## Project goal
web-info-extractor is a small Python tool. Given a web page URL, it:
- fetches the page HTML,
- extracts the page title (empty string if there is no `<title>`),
- extracts all valid hyperlinks from `<a href>`, converts relative URLs to
  absolute URLs, keeps only http/https links, removes duplicates while
  keeping first-seen order,
- prints the title, the number of unique links, and the link list.

## Development tools
- Python (version pinned in `.python-version`)
- uv for the Python environment, dependencies and running commands
- Git and GitHub for version control
- Runtime libraries: `requests` (HTTP), `beautifulsoup4` (HTML parsing)
- Development OS: Windows, PowerShell

## Code organization and style
- src layout: all source code lives in `src/web_info_extractor/`.
- Keep HTML parsing and HTTP fetching separate:
  - a pure function parses HTML and returns title + links (no network access);
  - a class fetches the page with `requests` and calls the parsing function.
- Core business code should be about 100 lines, at most 150.
- Use clear names, type hints and short docstrings. Follow PEP 8.
- HTTP requests must always set a timeout.
- Handle request failures with a clear, specific exception. Never silently
  return fake results.

## Rules for the coding agent
- Read this file and the relevant code before making changes.
- For non-trivial tasks, propose a plan first and wait for my confirmation.
- Only modify files needed for the current task; no unrelated refactoring.
- Manage dependencies only with `uv add` / `uv add --dev`; never edit
  `uv.lock` by hand and never use plain `pip install`.
- Run code with `uv run ...`.
- Do not run `git commit`, `git push`, or any command that changes the
  remote repository. I review and commit changes myself.
- Never write tokens, passwords or other secrets into the code.
- After finishing, summarize what changed and how to verify it.