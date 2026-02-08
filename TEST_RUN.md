# End-to-end test run on your laptop (with uv)

Follow these steps **in order** to set up a virtual environment with **uv**, install dependencies, and run a small generation test before pushing to GitHub or running on Kaggle/Colab.

---

## Quick copy-paste (after Step 0–1)

Once you’re in the project folder and have uv and Python 3.11+:

```powershell
uv venv
.\.venv\Scripts\Activate.ps1
uv pip install -r requirements.txt
uv pip install pytest pytest-cov
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

Then install Ollama, run `ollama pull llama3.2`, and:

```powershell
.\.venv\Scripts\python.exe -m lightning_synth.cli generate --model-size 1B --rows 5 --output-dir ./data/test_run --backend ollama --ollama-model llama3.2
```

Or use `uv run` (installs the project in editable mode):

```powershell
uv run python -m lightning_synth.cli generate --model-size 1B --rows 5 --output-dir ./data/test_run --backend ollama --ollama-model llama3.2
```

---

## Prerequisites

- **Python 3.11 or 3.12** installed and on your PATH.
- **uv** installed (see Step 0 if not).
- **Ollama** installed and a model pulled (e.g. `llama3.2`) for the generate step.

---

## Step 0 — Install uv (if you don’t have it)

**Windows (PowerShell):**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Then close and reopen your terminal, or refresh the path:

```powershell
$env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
```

**Check:**

```powershell
uv --version
```

---

## Step 1 — Open the project folder

```powershell
cd c:\Users\dines\Learning\Capstone\P4\P4_Synthetic_Data_Gen
```

(Use your actual path if different.)

---

## Step 2 — Create a virtual environment with uv

```powershell
uv venv
```

This creates a `.venv` folder in the project. Activate it:

**Windows (PowerShell):**

```powershell
.\.venv\Scripts\Activate.ps1
```

**Windows (CMD):**

```cmd
.\.venv\Scripts\activate.bat
```

You should see `(.venv)` in your prompt.

---

## Step 3 — Install dependencies with uv

Still in the same folder, with the venv activated:

```powershell
uv pip install -r requirements.txt
```

Optional (for running tests):

```powershell
uv pip install pytest pytest-cov
```

---

## Step 4 — Run the test suite (sanity check)

Using the venv’s Python:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

Or with uv (installs the project from pyproject.toml):

```powershell
uv run pytest tests/ -v
```

All tests should pass. If any fail, fix those before the generate step.

---

## Step 5 — Install and run Ollama (if not already)

1. **Download Ollama for Windows:** https://ollama.com/download  
2. Install and start Ollama (it usually runs in the background).
3. Pull a small model (e.g. 1B–3B for a quick test). **Use one word for the model name (no space):**

```powershell
ollama pull llama3.2
```

If you prefer a smaller/faster model:

```powershell
ollama pull phi3
```

Check that the model is there:

```powershell
ollama list
```

---

## Step 6 — End-to-end generate test (small run)

From the project root, with venv activated, run:

```powershell
.\.venv\Scripts\python.exe -m lightning_synth.cli generate --model-size 1B --rows 5 --output-dir ./data/test_run --backend ollama --ollama-model llama3.2
```

Alternatively, if `uv run` works for your project:

```powershell
uv run python -m lightning_synth.cli generate --model-size 1B --rows 5 --output-dir ./data/test_run --backend ollama --ollama-model llama3.2
```

- **`--rows 5`** keeps the test short (about 5 Ollama calls).
- Output goes to `./data/test_run/` (part files + `manifest.json`).

If you used `phi3`:

```powershell
uv run python -m lightning_synth.cli generate --model-size 1B --rows 5 --output-dir ./data/test_run --backend ollama --ollama-model phi3
```

---

## Step 7 — Verify the output

1. **Check that the folder and manifest exist:**

```powershell
Get-ChildItem .\data\test_run
```

You should see at least:

- `manifest.json`
- One or more `part-*.parquet` files

2. **Inspect the manifest:**

```powershell
Get-Content .\data\test_run\manifest.json
```

You should see `"total_rows": 5` (or the number of rows you requested).

3. **Optional — Quick read of the Parquet data:**

```powershell
.\.venv\Scripts\python.exe -c "import pyarrow.parquet as pq; t = pq.read_table('data/test_run/part-00000.parquet'); s = t.column('text')[0].as_py() if t.num_rows else ''; print(s[:200])"
```

This prints the start of the first generated text.

---

## Step 8 — Run a slightly larger test (optional)

If the 5-row run worked, try 20–50 rows to confirm stability:

```powershell
.\.venv\Scripts\python.exe -m lightning_synth.cli generate --model-size 1B --rows 20 --output-dir ./data/test_run_20 --backend ollama --ollama-model llama3.2
```

Then check:

```powershell
Get-Content .\data\test_run_20\manifest.json
```

---

## Troubleshooting

| Issue | What to do |
|-------|------------|
| `uv: command not found` | Install uv (Step 0) and ensure it’s on PATH. |
| `Python not found` / wrong Python | Install Python 3.11+ and run `uv venv` again; or use `uv venv --python 3.11`. |
| `Activate.ps1` cannot be loaded | Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser` once. |
| `Connection refused` / Ollama errors | Start Ollama (e.g. open the Ollama app or run `ollama serve`). |
| `model not found` | Run `ollama pull llama3.2` (or the model you passed to `--ollama-model`). |
| Tests fail | Run `uv pip install -r requirements.txt` and `uv pip install pytest` again; ensure you’re in the project root with venv activated. |

---

## Checklist before GitHub / Kaggle / Colab

- [ ] `uv venv` created and dependencies installed.
- [ ] `uv run pytest tests/ -v` passes.
- [ ] Ollama is installed and at least one model is pulled.
- [ ] `uv run python -m lightning_synth.cli generate ... --rows 5` completes and `data/test_run/manifest.json` shows the expected row count.
- [ ] You’re happy to push (no secrets in repo; `.env` is in `.gitignore`).

After this, you can push to GitHub or follow the README for Colab/Kaggle.
