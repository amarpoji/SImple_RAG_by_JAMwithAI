# LLM Provider Change: Ollama → DeepSeek

## Summary

Changed the primary LLM provider from **Ollama** (local) to **DeepSeek** (API-based).
The app had both providers wired in from the start — this change just
flips the switch and fixes the broken config.

## What Changed

### 1. `src/constants.py` — Fixed broken config

- **`LLM_PROVIDER = os.getenv("LLM_PROVIDER", "deepseek")`**
  Default provider is now `"deepseek"`. Override via the `LLM_PROVIDER`
  environment variable if you want to switch back to Ollama.

- **`DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "")`**
  The old line was corrupted (`DEEPSEEK_API_KEY=os.get...EY", "")`)
  and couldn't actually read an environment variable. Now it properly
  reads `DEEPSEEK_API_KEY` from your environment.

### 2. No code changes needed in `src/chat.py`

The project already had a complete `_deepseek_stream()` function using
the OpenAI-compatible SDK. The router in `run_llm_streaming()` checks
`LLM_PROVIDER` and dispatches to the right provider automatically.

## Why DeepSeek Over Ollama

| Factor              | Ollama (local)                  | DeepSeek (API)                  |
|---------------------|----------------------------------|----------------------------------|
| **Speed**           | CPU-only / slow GPU              | Very fast (server-side GPU)     |
| **Response quality**| Small models (1B-8B params)      | DeepSeek-V3 (671B mixture)      |
| **Latency**         | High on consumer hardware        | Low (< 1s first token)          |
| **Cost**            | Free (your electricity)          | ~$0.27 per 1M input tokens      |
| **Internet needed** | No                               | Yes                             |
| **Setup effort**    | Must pull & run model server     | Just set API key                |

DeepSeek will give you significantly better answers and faster responses
if you have a working internet connection and an API key.

## What You Need to Do

### 1. Get a DeepSeek API Key

Go to: https://platform.deepseek.com/api_keys

- Sign in (or create an account)
- Click "Create API key"
- Copy the key (starts with `sk-...`)

### 2. Set the API Key (pick ONE method)

**Option A — Set as environment variable (recommended):**

```bash
export DEEPSEEK_API_KEY="sk-your-key-here"
```

Add this to your `~/.bashrc`, `~/.zshrc`, or `.env` file so it persists.

**Option B — Edit `src/constants.py`:**
```python
DEEPSEEK_API_KEY = "sk-your-key-here"   # hardcoded (less secure)
```

### 3. Install dependencies

The `.venv` in the project is empty/broken. Recreate it:

```bash
cd /mnt/c/Users/USER/Desktop/coding_project/Simple_RAG/build_your_local_RAG_system
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

The `openai` package (needed for DeepSeek) is already listed in
`requirements.txt`.

### 4. Run the app

```bash
cd /mnt/c/Users/USER/Desktop/coding_project/Simple_RAG/build_your_local_RAG_system
source .venv/bin/activate
export DEEPSEEK_API_KEY="sk-..."   # if not in your shell profile
streamlit run Welcome.py
```

The sidebar will show: **LLM Provider: Deepseek**

## How to Switch Back to Ollama

Set the environment variable before running:

```bash
export LLM_PROVIDER=ollama
export OLLAMA_MODEL_NAME=llama3.2:1b   # or whatever you have pulled
```

Or edit `src/constants.py`:

```python
LLM_PROVIDER = "ollama"
```

Then restart the app.

## Model Options

### DeepSeek models:

| Model Name           | Description                        |
|----------------------|------------------------------------|
| `deepseek-chat`      | General purpose (DeepSeek-V3)      |
| `deepseek-reasoner`  | Reasoning model (DeepSeek-R1)      |

Set via `DEEPSEEK_MODEL_NAME` in constants or env.

### Ollama models:

Change `OLLAMA_MODEL_NAME` in constants or env. Must be pulled locally:

```bash
ollama pull llama3.2:3b   # example — bigger model, better quality
```
