# Copyright (c) 2026 Eric Gitangu <developer.ericgitangu@gmail.com>
# SPDX-License-Identifier: MIT

FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl ca-certificates git \
    && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir openai
WORKDIR /workspace
RUN mkdir -p /logs

# uv pre-install for fast kimi-cli setup (Harbor swarm-kimi pattern)
RUN curl -LsSf https://astral.sh/uv/0.7.13/install.sh | sh
ENV PATH="/root/.local/bin:${PATH}"
