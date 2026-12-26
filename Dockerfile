FROM python:3.15-slim

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/

ENV UV_PYTHON_DOWNLOADS=never \
    UV_LINK_MODE=copy

WORKDIR /app

COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-install-project

COPY README.md ./
COPY src ./src
COPY tests ./tests
RUN uv sync --locked

CMD ["uv", "run", "--no-sync", "pytest", "-q"]