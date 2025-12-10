# agents.py
from .model_client import generate
import os
import json
from typing import Dict, List

# ---------- Story Parser Agent ----------
def parse_story_to_tasks(story: str) -> List[Dict]:
    """
    Input: plain user story.
    Output: list of simple tasks (dict with id, title, desc).
    """
    prompt = f"""
You are a Story Parser. Convert the user story into 3-6 clear development tasks with short titles
and short descriptions as JSON array. Example output:
[
  {{ "id": 1, "title": "Create frontend skeleton", "desc": "React app with a page showing Hello" }},
  ...
]
User story:
\"\"\"{story}\"\"\"
"""
    resp = generate(prompt, max_tokens=400)
    # try to find JSON in the response
    try:
        # naive JSON extraction
        start = resp.find("[")
        end = resp.rfind("]") + 1
        tasks_json = resp[start:end]
        tasks = json.loads(tasks_json)
        return tasks
    except Exception:
        # fallback: return single task
        return [{"id": 1, "title": "build app", "desc": story}]

# ---------- Code Agent ----------
def generate_code_for_task(task: Dict, project_dir: str) -> Dict:
    """
    Generates file(s) for a single task and writes them to project_dir.
    Returns a dict with created files and content.
    """
    prompt = f"""
You are a Code Generator. Create code/files to accomplish the following task.
Task title: {task['title']}
Task description: {task['desc']}
Return a JSON array of objects with fields: path (relative), content (the file contents).
Only output valid JSON.
"""
    resp = generate(prompt, max_tokens=800)
    try:
        start = resp.find("[")
        end = resp.rfind("]") + 1
        files = json.loads(resp[start:end])
    except Exception:
        # if parsing fails, create a simple README
        files = [{"path": "README.md", "content": f"# {task['title']}\n\n{task['desc']}"}]

    # write files
    created = []
    for f in files:
        path = os.path.join(project_dir, f["path"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(f["content"])
        created.append(f["path"])
    return {"task_id": task.get("id"), "created_files": created}

# ---------- Testing Agent ----------
def generate_tests_for_project(project_dir: str) -> List[str]:
    """
    Ask model to generate simple pytest tests for the project.
    """
    prompt = f"""
You are TestGen. Inspect the project files in a typical project and create pytest tests to validate basic behavior.
Return JSON array of objects: {{ "path": "tests/test_basic.py", "content": "<test code>" }}
Project files: (list top-level files)
"""
    # For simplicity, we won't list files to the model in this MVP; instead, ask for a tiny smoke test.
    resp = generate(prompt, max_tokens=400)
    try:
        start = resp.find("[")
        end = resp.rfind("]") + 1
        tests = json.loads(resp[start:end])
    except Exception:
        tests = [{"path": "tests/test_smoke.py", "content": "def test_smoke():\n    assert True"}]

    created = []
    import os
    for t in tests:
        path = os.path.join(project_dir, t["path"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(t["content"])
        created.append(t["path"])
    return created
