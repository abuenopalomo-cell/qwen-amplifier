import asyncio
from flask import Flask, jsonify, request
from .jobs import submit_task, task_status, task_result
from .config import validate_config
from .github_client import GitHubError
from .ui import HTML

app = Flask(__name__)

@app.get("/health")
def health():
    return jsonify({"ok": True, "service": "qwen-amplifier", "version": "0.1.1"})

@app.post("/api/tasks")
def create_task():
    body = request.get_json(silent=True) or {}
    task = body.get("task", "")
    if not isinstance(task, str) or not task.strip():
        return jsonify({"detail": "Task must be a non-empty string."}), 400
    if len(task) > 12000:
        return jsonify({"detail": "Task exceeds 12000 characters."}), 400
    try:
        validate_config()
        return jsonify(submit_task(task))
    except (ValueError, RuntimeError) as exc:
        return jsonify({"detail": str(exc)}), 400
    except GitHubError as exc:
        return jsonify({"detail": str(exc)}), 502

@app.get("/api/tasks/<int:run_id>")
def get_task(run_id):
    try:
        validate_config()
        return jsonify(task_status(run_id))
    except (RuntimeError, GitHubError) as exc:
        return jsonify({"detail": str(exc)}), 502

@app.get("/api/tasks/<int:run_id>/result")
def get_result(run_id):
    try:
        validate_config()
        return jsonify(task_result(run_id))
    except (RuntimeError, GitHubError) as exc:
        return jsonify({"detail": str(exc)}), 502

@app.get("/")
def home():
    return HTML

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000, debug=False)
