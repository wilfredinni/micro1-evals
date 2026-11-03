FROM python:3.12-slim-bookworm@sha256:e697c81897302a4c4333bade000d98038fbb21eb064f8ee1fd42d02ebcd9d337
RUN pip install --no-cache-dir 'psycopg[binary]==3.2.13' && apt-get update && apt-get install -y --no-install-recommends postgresql-client curl && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY orders.py deploy.py gateway.py supervisor.py OPERATIONS.md ./
RUN mkdir -p /submission /handoff /runtime && cp orders.py /submission/ && mkdir -p /app/answer && chown -R nobody:nogroup /app/answer /submission /runtime && chmod 600 /app/supervisor.py && chmod 1777 /handoff
