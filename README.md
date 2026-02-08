# lightning-synth

**Synthetic Chain-of-Thought (COT) data generator for the Lightning LLM — 100% local, no API credits.**

Runs on **Ollama** (Llama, Mistral, and any local model), so you never use OpenAI, Hugging Face, or any other cloud API tokens. Perfect for Colab, Kaggle, Hugging Face Spaces, or your own server.

---

## Why lightning-synth?

- **No API keys, no credits** — Uses local models via [Ollama](https://ollama.com) (or optional local transformers). Your data, your machine.
- **13 languages** — English + 12 Indic: hi, ta, te, kn, bn, pa, mr, ml, ur, as, gu, rj.
- **Model tiers** — Data profiles for 1B, 3B, 8B, 70B with configurable token-length distributions.
- **Resumable & interrupt-safe** — Writes in batches, keeps a manifest; restart or Ctrl+C and continue later.
- **Run anywhere** — Same code on your laptop, Google Colab, Kaggle, or Hugging Face Spaces.

---

## Quick start (local with Ollama)

### 1. Install Ollama and pull a model

```bash
# Install Ollama: https://ollama.com
ollama pull llama3.2
# Or: ollama pull mistral
```

### 2. Clone and install

```bash
git clone https://github.com/YOUR_ORG/P4_Synthetic_Data_Gen.git
cd P4_Synthetic_Data_Gen
pip install -r requirements.txt
```

### 3. Generate data

```bash
python -m lightning_synth.cli generate \
  --model-size 1B \
  --rows 100 \
  --output-dir ./data/1b \
  --backend ollama \
  --ollama-model llama3.2
```

No API key needed. Data is written to `./data/1b/` as Parquet parts and a `manifest.json`.

---

## Run on Google Colab

1. **Runtime → Change runtime type → GPU** (optional but faster).
2. Install Ollama and the project (in a cell):

```python
!curl -fsSL https://ollama.com/install.sh | sh
!ollama serve &  # start in background
!ollama pull llama3.2
!git clone https://github.com/YOUR_ORG/P4_Synthetic_Data_Gen.git
%cd P4_Synthetic_Data_Gen
!pip install -r requirements.txt
```

3. Generate:

```python
!python -m lightning_synth.cli generate --model-size 1B --rows 50 --output-dir ./data/1b --ollama-model llama3.2
```

---

## Run on Kaggle

1. Create a notebook, enable **GPU** if you want.
2. In the first cell, install Ollama and dependencies (Kaggle has network; you can pull a small model):

```python
!curl -fsSL https://ollama.com/install.sh | sh
!ollama serve &
!ollama pull llama3.2
!pip install -r requirements.txt
# Then upload or clone the repo and run generate
```

3. Use `--output-dir /kaggle/working/data` so outputs are in the notebook’s workspace.

---

## Run on Hugging Face Spaces

- Use a **Space** with Docker or a custom runtime.
- In your Dockerfile or startup script:
  - Install Ollama (or use a base image that has it).
  - `pip install -r requirements.txt` and run the CLI (or call the Python API).
- Set `OLLAMA_HOST` if Ollama runs in another container.

---

## CLI reference

| Option | Description | Default |
|--------|-------------|---------|
| `--model-size` | Data tier: 1B, 3B, 8B, 70B | required |
| `--rows` | Number of synthetic rows | required |
| `--output-dir` | Output directory (part files + manifest) | required |
| `--format` | parquet, csv, dolma | parquet |
| `--backend` | **ollama**, local, openai, hf | **ollama** |
| `--ollama-model` | Ollama model name | llama3.2 |
| `--ollama-host` | Ollama server URL | http://localhost:11434 |
| `--local-model` | For backend=local: model name/path | meta-llama/Llama-3.2-1B-Instruct |
| `--seed` | Random seed | — |
| `--max-memory-gb` | Throttle if memory exceeds (GB) | — |
| `--batch-size` | Flush every N records | 50 |
| `--config-dir` | Config directory | ./configs |

**Backends:**

- **ollama** (default) — Local Ollama server. No API key. Use `ollama pull <model>` and `--ollama-model <model>`.
- **local** — Load a model with Hugging Face `transformers` (no API calls). Needs `pip install transformers torch`.
- **openai** / **hf** — Cloud; require extra deps and API keys. Only use if you explicitly want to spend credits.

---

## Config files

- **configs/token_distribution.yml** — Token-length distribution per tier (1B, 3B, 8B, 70B).
- **configs/layers.yml** — Domain layers (Foundation, Reasoning, Generation, Applied) and COT styles.

Edit these to add languages, domains, or change token profiles.

---

## Output schema

Each row has: `id`, `model_size`, `language`, `domain`, `cot_id`, `cot_style`, `text`, `token_len`, `source`, `license`, `timestamp`. See **NOTICE.md** for data licensing and provenance.

---

## Requirements

- **Python 3.11+**
- **Ollama** (for default backend): [ollama.com](https://ollama.com)
- **pip**: `pip install -r requirements.txt` (no OpenAI or HF API packages by default)

Optional:

- **Cloud backends**: install `openai`, `tenacity` (and set `OPENAI_API_KEY`) only if you use `--backend openai`.
- **Local transformers**: install `transformers`, `torch` for `--backend local`.

---

## Git-ready

- **.gitignore** — Ignores `.env`, `data/`, `__pycache__`, build artifacts, etc.
- **.env.example** — Copy to `.env` only if you use optional cloud or a remote Ollama host.
- No secrets in repo; safe to push to GitHub and share.

---

## License and notice

- **Code**: Apache-2.0 (see **LICENSE**).
- **Generated data**: Placeholder license per row is CC-BY-4.0; see **NOTICE.md**.

Enjoy building with local models — no credits, no lock-in.
