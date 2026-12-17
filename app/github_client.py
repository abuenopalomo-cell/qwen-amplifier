import httpx
from .config import GITHUB_API, GITHUB_TOKEN, GITHUB_REPOSITORY, GITHUB_REF, GITHUB_WORKFLOW

class GitHubError(RuntimeError): pass

class GitHubClient:
    def __init__(self):
        self.headers = {"Accept":"application/vnd.github+json","Authorization":f"Bearer {GITHUB_TOKEN}","X-GitHub-Api-Version":"2022-11-28"}

    async def dispatch(self, task: str):
        url=f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/workflows/{GITHUB_WORKFLOW}/dispatches"
        async with httpx.AsyncClient(timeout=30) as c:
            r=await c.post(url,headers=self.headers,json={"ref":GITHUB_REF,"inputs":{"task":task}})
        if r.status_code != 204: raise GitHubError(f"GitHub dispatch failed ({r.status_code}): {r.text[:400]}")

    async def latest_runs(self, limit=15):
        url=f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/workflows/{GITHUB_WORKFLOW}/runs"
        async with httpx.AsyncClient(timeout=30) as c: r=await c.get(url,headers=self.headers,params={"per_page":limit})
        if r.status_code != 200: raise GitHubError(f"Could not list runs ({r.status_code}): {r.text[:400]}")
        return r.json().get("workflow_runs",[])

    async def get_run(self, run_id):
        async with httpx.AsyncClient(timeout=30) as c: r=await c.get(f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/runs/{run_id}",headers=self.headers)
        if r.status_code != 200: raise GitHubError(f"Could not read run ({r.status_code})")
        return r.json()

    async def artifacts(self, run_id):
        async with httpx.AsyncClient(timeout=30) as c: r=await c.get(f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/runs/{run_id}/artifacts",headers=self.headers)
        if r.status_code != 200: raise GitHubError(f"Could not list artifacts ({r.status_code})")
        return r.json().get("artifacts",[])

    async def download_artifact_zip(self, artifact_id):
        async with httpx.AsyncClient(timeout=60,follow_redirects=True) as c: r=await c.get(f"{GITHUB_API}/repos/{GITHUB_REPOSITORY}/actions/artifacts/{artifact_id}/zip",headers=self.headers)
        if r.status_code != 200: raise GitHubError(f"Could not download artifact ({r.status_code})")
        return r.content
