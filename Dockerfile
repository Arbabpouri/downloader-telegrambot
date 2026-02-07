FROM python:3.13.7-slim-bookworm AS builder

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

COPY pyproject.toml uv.lock ./

RUN uv sync --frozen --no-dev --no-install-project

COPY . .

RUN uv sync --frozen --no-dev

RUN cd /app/bot && uv run pybabel compile -d locales -D messages && \
    echo "Verifying compiled translation files..." && \
    for lang_dir in /app/bot/locales/*/; do \
        if [ -d "$lang_dir/LC_MESSAGES" ]; then \
            lang=$(basename "$lang_dir"); \
            if [ ! -f "$lang_dir/LC_MESSAGES/messages.mo" ]; then \
                echo "Warning: Missing .mo file for language '$lang'"; \
            fi; \
        fi; \
    done

FROM python:3.13.7-slim-bookworm

RUN groupadd -g 1000 appuser && useradd -u 1000 -g appuser appuser

WORKDIR /app

# Copy virtual env, app code, locales, uv binary
COPY --from=builder /app/.venv /app/.venv
COPY . .
COPY --from=builder /app/bot/locales /app/bot/locales
COPY --from=builder /bin/uv /bin/uv

RUN mkdir -p /home/appuser/.cache/uv && chown -R appuser:appuser /home/appuser/.cache
RUN mkdir -p /app/sessions && chown appuser:appuser /app/sessions

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH="/app"

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
  CMD python -c "import sys; sys.exit(0)" || exit 1

# Start scripts
RUN echo '#!/bin/bash\n\
set -e\n\
echo "Starting Downloader..."\n\
echo "Removing corrupted session file if any..."\n\
uv run python -m bot.preflight\n\
echo "Compiling translations..."\n\
cd /app/bot && rm -f locales/*/LC_MESSAGES/*.mo && uv run pybabel compile -d locales -D messages \n\
echo "Running database migrations..."\n\
cd /app/ && uv run alembic upgrade head\n\
echo "Migrations completed. Starting bot..."\n\
uv run bot' > /app/start.sh && chmod +x /app/start.sh

RUN echo '#!/bin/bash\n\
echo "Starting Worker..."\n\
uv run worker' > /app/rq.sh && chmod +x /app/rq.sh

# Ensure appuser owns everything and run as appuser
RUN chown -R appuser:appuser /app
USER appuser

CMD ["/bin/bash", "/app/start.sh"]
