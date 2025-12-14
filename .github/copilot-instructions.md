## Repository: kaggle_agent_project — Copilot instructions

These instructions give an AI coding agent immediate, actionable context for working on this repo.

Key files and purpose
- `agent.py` — main orchestration entrypoint (currently empty in workspace). Check here for how user intends to run agents.
- `config.py` — configuration and secrets placeholder (empty in workspace). Kaggle credentials are loaded from `kaggle/kaggle.json` or environment variables; keep secrets out of git.
- `tools/kaggle_tools.py` — utility wrapper around the official Kaggle CLI/python API. Important examples:
  - `KaggleTools.search_datasets(query, max_results=5)` returns a list of dataset metadata (uses `KaggleApi().dataset_list`).
  - `KaggleTools.download_dataset(dataset_ref, path="./data")` downloads and unzips datasets into the `data/` folder.
- `tools/data_tools.py` — data processing helpers (present but currently empty). Add functions here that manipulate files placed under `data/`.

Project-specific conventions
- Data lives under `data/`. Downloaded datasets are unzipped into `data/` and code expects CSV files there.
- Kaggle credentials: this repo uses the standard Kaggle `kaggle.json` placed under `kaggle/`. The `KaggleApi()` from the `kaggle` package will authenticate automatically when `kaggle.json` is available in the environment or home path.
- Minimal, synchronous orchestration: `tools/kaggle_tools.py` is written as a simple class (no async). Follow this pattern for new utilities: light-weight classes with small methods that return primitive dictionaries/lists.

Developer workflows and commands
- Install runtime dependencies (recommended inside a venv): the repo doesn't include a lockfile; typical deps are `kaggle` and common data libs. Example:
  ```bash
  python -m venv .venv
  source .venv/bin/activate
  pip install --upgrade pip
  pip install kaggle pandas tqdm
  ```
- Running downloads locally
  - Ensure `kaggle/kaggle.json` exists with your Kaggle API token, or set `KAGGLE_USERNAME` and `KAGGLE_KEY` env vars.
  - Run code that imports `tools.kaggle_tools.KaggleTools` and call `download_dataset(...)` — downloads go to `./data` by default.

Patterns and examples to reference
- Error handling: `KaggleTools` methods return dicts with `status`/`message` on failure — new code should follow that shape for consistent caller handling.
- File discovery after download: code expects to list `os.listdir(download_path)` and filter `.csv` files (see `download_dataset`). When adding new dataset-unpack logic, keep the same result keys: `status`, `path`, `files`, `csv_files`.

Integration points and tests
- External dependency: the `kaggle` PyPI package. Network access and valid credentials are required for integration tests or runs that hit Kaggle.
- There are currently no unit tests in the repo. When adding tests, keep them isolated from the network; mock `KaggleApi` calls with a small fake that implements `dataset_list` and `dataset_download_files`.

Small editing rules for AI agents
- Preserve existing public function signatures in `tools/kaggle_tools.py` when changing behavior; callers (e.g., `agent.py`) may rely on returned dict shapes.
- Do not add secrets or print them. If you need credentials to run, document how to provide them in `kaggle/kaggle.json` or via env vars.
- Keep changes minimal and testable locally (prefer adding a small smoke-run script under `scripts/` rather than changing multiple files at once).

If anything in these instructions is unclear or you want more detail about how `agent.py` should orchestrate tasks, tell me what the intended run flow is (examples: "download->preprocess->train"), and I'll update the guidance.
