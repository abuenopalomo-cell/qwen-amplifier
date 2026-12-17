import os
from dotenv import load_dotenv
load_dotenv()
GITHUB_TOKEN = os.getenv("GITHUB_TOKEN", "")
GITHUB_REPOSITORY = os.getenv("GITHUB_REPOSITORY", "")
GITHUB_REF = os.getenv("GITHUB_REF", "main")
GITHUB_WORKFLOW = os.getenv("GITHUB_WORKFLOW", "qwen-task.yml")
GITHUB_API = "https://api.github.com"
MAX_TASK_CHARS = 12000

def validate_config():
    missing = []
    if not GITHUB_TOKEN: missing.append("GITHUB_TOKEN")
    if not GITHUB_REPOSITORY or "/" not in GITHUB_REPOSITORY:
        missing.append("GITHUB_REPOSITORY (OWNER/REPO)")
    if missing: raise RuntimeError("Missing configuration: " + ", ".join(missing))
