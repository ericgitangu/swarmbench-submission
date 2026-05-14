FROM python:3.12-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates git \
    && rm -rf /var/lib/apt/lists/*

# Copy the bundled CVE corpus — the agent reads these files at runtime
# This is input data, NOT tests or solution artifacts
COPY input_artifacts/ /input_artifacts/

WORKDIR /workspace
RUN mkdir -p /logs/agent

# Install uv for kimi-cli agent tooling
RUN curl -LsSf https://astral.sh/uv/0.7.13/install.sh | sh
ENV PATH="/root/.local/bin:${PATH}"

# NOTE: openai and test-only deps are intentionally NOT installed here.
# They are installed inside tests/test.sh to keep the runtime image clean.
