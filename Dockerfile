# Ét image til både Flask-backend og Streamlit-frontend.
# Docker Compose vælger, hvilken af dem en container starter.
FROM python:3.12-slim

# uv installerer de låste dependencies fra uv.lock.
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never \
    PYTHONUNBUFFERED=1 \
    PATH="/app/.venv/bin:$PATH"

# Installér dependencies først, så Docker kan genbruge laget ved kodeændringer.
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --frozen --no-dev --no-install-project

# Kopiér resten af projektet (se .dockerignore for det, der udelades).
COPY . .
RUN uv sync --frozen --no-dev

EXPOSE 5001 8501
