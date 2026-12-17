import io
import json
import time
import zipfile
from .github_client import GitHubClient
from .config import MAX_TASK_CHARS

def submit_task(task: str):
    task = (task or "").strip()
    if not task:
        raise ValueError("Task cannot be empty.")
    if len(task) > MAX_TASK_CHARS:
        raise ValueError(f"Task exceeds {MAX_TASK_CHARS} characters.")
    gh = GitHubClient()
    before = gh.latest_runs(20)
    old = {x["id"] for x in before}
    gh.dispatch(task)
    for _ in range(10):
        time.sleep(2)
        candidates = [x for x in gh.latest_runs(20) if x["id"] not in old and x.get("event") == "workflow_dispatch"]
        if candidates:
            run = candidates[0]
            return {"run_id": run["id"], "status": run["status"], "conclusion": run.get("conclusion"), "html_url": run.get("html_url"), "created_at": run.get("created_at")}
    return {"status": "dispatched", "run_id": None, "message": "Workflow dispatched. Run ID not visible yet; check GitHub Actions."}

def task_status(run_id: int):
    r = GitHubClient().get_run(run_id)
    return {"run_id": run_id, "status": r.get("status"), "conclusion": r.get("conclusion"), "html_url": r.get("html_url"), "updated_at": r.get("updated_at")}

def task_result(run_id: int):
    gh = GitHubClient()
    run = gh.get_run(run_id)
    if run.get("status") != "completed":
        return {"ready": False, "status": run.get("status")}
    art = next((a for a in gh.artifacts(run_id) if a.get("name") == "qwen-result" and not a.get("expired")), None)
    if not art:
        return {"ready": False, "error": "No qwen-result artifact found.", "conclusion": run.get("conclusion")}
    raw = gh.download_artifact_zip(art["id"])
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        name = next((n for n in archive.namelist() if n.endswith("result.json")), None)
        if not name:
            return {"ready": False, "error": "result.json missing from artifact"}
        data = json.loads(archive.read(name).decode("utf-8"))
    return {"ready": True, "conclusion": run.get("conclusion"), "result": data}
