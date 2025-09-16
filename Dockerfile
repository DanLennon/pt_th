FROM python:3.12-slim-trixie
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ARG ENV_FILE
ARG CERTS_DIR

ADD . /app
WORKDIR /app

#
# Set defaults if not provided
ENV ENV_FILE_PATH=/app/.env
ENV CERTS_DIR_PATH=/app/certs

RUN uv sync --locked

COPY ${ENV_FILE} ${ENV_FILE_PATH}
COPY ${CERTS_DIR} ${CERTS_DIR_PATH}


CMD ["uv", "run", "-m", "app.hardware_monitor"]