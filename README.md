# Qwen Amplifier 0.1.1 — Termux-compatible Gateway

Local control plane, remote inference. The browser, Gateway and MCP bridge run on your Android/Termux device; Ollama + Qwen3 4B run in an ephemeral GitHub Actions runner.

## Requirements
- Python 3.11+ (tested target includes Termux Python 3.14 on ARM64)
- Public GitHub repository containing this project
- Fine-grained GitHub token scoped only to this repository: Actions read/write; Metadata read
- No local GPU, Ollama or Qwen installation required

## Termux setup
```bash
pkg update -y
pkg install python git -y
git clone https://github.com/abuenopalomo-cell/qwen-amplifier.git
cd qwen-amplifier
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
nano .env
chmod 600 .env
python -m app.main
```

Open http://127.0.0.1:8000. The Gateway uses Flask and Python's standard-library HTTP client; it deliberately avoids FastAPI/Pydantic Core and native Rust compilation so it can install more easily in Termux. If you already cloned the repository, run `git pull` before installing the updated requirements.

Set `GITHUB_TOKEN`, `GITHUB_REPOSITORY=abuenopalomo-cell/qwen-amplifier`, and `GITHUB_REF=main` in `.env`. Never commit this file.

## Claude Desktop (MCP)
The MCP stdio bridge uses only Python's standard library. Add this to Claude Desktop's `claude_desktop_config.json`, adjusting the absolute project path and Python executable:

```json
{
  "mcpServers": {
    "qwen-amplifier": {
      "command": "python",
      "args": ["-m", "mcp_server.server"],
      "cwd": "ABSOLUTE_PATH_TO_QWEN_AMPLIFIER",
      "env": {"QWEN_AMPLIFIER_URL": "http://127.0.0.1:8000"}
    }
  }
}
```

Restart Claude Desktop. Tools: `qwen_submit_task`, `qwen_task_status`, `qwen_task_result`. Claude Desktop is an optional client; Qwen performs the delegated task.

## Important limits and safety
- Each task starts a fresh GitHub Actions runner. Ollama is installed and `qwen3:4b` pulled for each job; model caching is not assumed.
- Standard hosted runners are CPU-only. Inference may be slow and Actions quotas/concurrency policies still apply.
- The MVP returns generated text as an artifact. It does not yet edit or commit files in a target project.
- Gateway binds to localhost by default. Do not expose it publicly without authentication and TLS.
- The workflow does not receive your personal access token.
- A public repository is not a private workspace. Avoid putting confidential source code or personal data into prompts.
- Qwen3 4B plus orchestration is not guaranteed to match a frontier model's reasoning ability.
