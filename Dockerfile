# Minimal runtime for lightning-synth (local-first, no API keys)
# Use with Ollama on host or in another container; set OLLAMA_HOST if needed.
FROM python:3.11-slim

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY lightning_synth ./lightning_synth
COPY configs ./configs
COPY scripts ./scripts

ENTRYPOINT ["python", "-m", "lightning_synth.cli"]
CMD ["--help"]
