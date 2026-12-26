# web-info-extractor

A small command-line tool that fetches a web page and prints its title and links.

## Usage

```bash
uv sync
uv run web-info-extractor https://example.com/
```

## Development

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
```

## Build the package

```bash
uv build
```

## Run the tests in Docker

```bash
docker build -t web-info-extractor:0.1.0 .
docker run --rm web-info-extractor:0.1.0
```