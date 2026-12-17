# Qwen Amplifier 0.1 — GitHub Edition

Local control plane, remote inference. The browser, Gateway and MCP bridge run on your computer; Ollama + Qwen3 4B run in an ephemeral GitHub Actions runner.

## Requirements
- Python 3.11+
- Public GitHub repository containing this project
- Fine-grained GitHub token scoped to this repository: Actions read/write; Contents read-only
- No local GPU, Ollama or Qwen installation required

## Setup
1. Create a public GitHub repository named `qwen-amplifier` and push this project to its default branch.
2. Create a fine-grained PAT scoped only to that repository with Actions: Read and write; Contents: Read-only.
3. Copy `.env.example` to `.env`; set `GITHUB_TOKEN`, `GITHUB_REPOSITORY=OWNER/REPO`, and `GITHUB_REF=main`.
4. Install and start:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

5. Open http://127.0.0.1:8000 and submit a task.

## Claude Desktop (MCP)
Add this to Claude Desktop's `claude_desktop_config.json`, adjusting the absolute path:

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

Restart Claude Desktop. Tools: `qwen_submit_task`, `qwen_task_status`, `qwen_task_result`.
Claude Desktop is an optional MCP client; it does not replace its own model. Qwen performs the delegated task.

## Important limits and safety
- Each task starts a fresh GitHub Actions runner. Ollama is installed and `qwen3:4b` pulled for each job; model caching is not assumed.
- Standard hosted runners are CPU-only. Inference may be slow and Actions quotas/concurrency policies still apply.
- The MVP returns generated text as an artifact. It does not yet edit or commit files in a target project.
- Keep `.env` private. Never commit tokens or secrets. Gateway binds to localhost by default.
- Do not expose this Gateway publicly without authentication and TLS.
- The workflow does not receive your personal access token.
- A public repository is not a private workspace. Avoid putting confidential source code or personal data into prompts.
- Qwen3 4B plus orchestration is not guaranteed to match a frontier Claude model's reasoning ability.
