FROM python:3.13.18-slim AS builder

WORKDIR /app

RUN python -m venv /app/venv

ENV PATH="/app/venv/bin:$PATH"

COPY ./requirements/ /app/requirements/

RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r ./requirements/base.txt

# ==========================BUILDER TEST==============================

FROM python:3.13.18-slim AS builder_test

WORKDIR /app_test

RUN python -m venv venv

COPY ./requirements/ /app_test/requirements/

ENV PATH=/app_test/venv/bin:$PATH

RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -r requirements/tests.txt

# ============================= TESTER ================================

FROM python:3.13.18-slim AS tester

WORKDIR /app_test

COPY --from=builder_test /app_test/venv /app_test/venv

ENV PATH="/app_test/venv/bin:$PATH"

COPY . /app_test/

CMD ["pytest"]

# ============================== PRODUCTION =============================

FROM python:3.13.18-slim

WORKDIR /app

COPY --from=builder /app/venv/ /app/venv/

COPY . /app/

ENV PATH="/app/venv/bin:$PATH"

EXPOSE 3000

CMD ["gunicorn","--bind","0.0.0.0:3000","app.wsgi:app"]