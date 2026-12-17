import os, httpx
from mcp.server.fastmcp import FastMCP
BASE=os.getenv("QWEN_AMPLIFIER_URL","http://127.0.0.1:8000").rstrip("/")
mcp=FastMCP("qwen-amplifier")

@mcp.tool()
async def qwen_submit_task(task:str)->dict:
    # Delegates work to Qwen3 4B on GitHub Actions.
    async with httpx.AsyncClient(timeout=40) as c:
        r=await c.post(f"{BASE}/api/tasks",json={"task":task});r.raise_for_status();return r.json()

@mcp.tool()
async def qwen_task_status(run_id:int)->dict:
    # Reads the GitHub Actions run status.
    async with httpx.AsyncClient(timeout=30) as c:
        r=await c.get(f"{BASE}/api/tasks/{run_id}");r.raise_for_status();return r.json()

@mcp.tool()
async def qwen_task_result(run_id:int)->dict:
    # Fetches the result artifact after completion.
    async with httpx.AsyncClient(timeout=60) as c:
        r=await c.get(f"{BASE}/api/tasks/{run_id}/result");r.raise_for_status();return r.json()

if __name__=="__main__": mcp.run(transport="stdio")
