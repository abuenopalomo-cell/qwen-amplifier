from pathlib import Path

def test_workflow_dispatch_exists():
    workflow=Path(".github/workflows/qwen-task.yml").read_text()
    assert "workflow_dispatch" in workflow
    assert "qwen3:4b" in workflow

def test_result_contract():
    worker=Path("worker/run_task.py").read_text()
    assert "output/result.json" in worker
    assert '"answer"' in worker
