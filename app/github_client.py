import json
import urllib.error
import urllib.parse
import urllib.request
from .config import GITHUB_API, GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_REF, GITHUB_WORKFLOW

class GitHubError(RuntimeError):
    pass

class GitHubClient:
    def __init__(self):
        self.headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "Qwen-Amplifier-Gateway",
        }

    def _request(self, method, url, payload=None, timeout=60):
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(url, data=data, headers=self.headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as response:
                raw = response.read()
                return response.status, json.loads(raw.decode()) if raw else None
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:400]
            raise GitHubError(f"GitHub API error ({exc.code}): {detail}") from exc
        except urllib.error.URLError as exc:
            raise GitHubError(f"GitHub connection error: {exc}") from exc

    def dispatch(self, task):
        url = f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/workflows/{GITHUB_WORKFLOW}/dispatches"
        self._request("POST", url, {"ref": GITHUB_REF, "inputs": {"task": task}})

    def latest_runs(self, limit=15):
        url = f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/workflows/{GITHUB_WORKFLOW}/runs?per_page={limit}"
        _, data = self._request("GET", url)
        return (data or {}).get("workflow_runs", [])

    def get_run(self, run_id):
        _, data = self._request("GET", f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/runs/{run_id}")
        return data

    def artifacts(self, run_id):
        _, data = self._request("GET", f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/runs/{run_id}/artifacts")
        return (data or {}).get("artifacts", [])

    def download_artifact_zip(self, artifact_id):
        url = f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/artifacts/{artifact_id}/zip"
        request = urllib.request.Request(url, headers=self.headers)
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return response.read()
        except Exception as exc:
            raise GitHubError(f"Artifact download failed: {exc}") from exc
