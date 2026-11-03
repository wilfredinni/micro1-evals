FROM python:3.13-slim@sha256:d98cc29d3266e535dd9da1099688d9cb3ca4753813571e071763d17725460962
RUN apt-get update && apt-get install -y --no-install-recommends sqlite3 && rm -rf /var/lib/apt/lists/*
WORKDIR /work
COPY schema.sql data.sql migration.sql README.md ./
RUN cat schema.sql data.sql | sqlite3 -bail ledger.sqlite && chmod 444 ledger.sqlite
