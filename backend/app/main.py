# main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .agents import parse_story_to_tasks, generate_code_for_task, generate_tests_for_project
import uuid, os
from pathlib import Path
from .sandbox import run_tests
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow your React app
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE = Path(__file__).parent.parent.resolve()
GENERATED = BASE / "generated_projects"
GENERATED.mkdir(exist_ok=True)

class StoryRequest(BaseModel):
    story: str
    project_name: str = "demo_project"

@app.post("/create")
def create_project(req: StoryRequest):
    # 1) parse to tasks
    tasks = parse_story_to_tasks(req.story)

    # 2) create project dir
    pid = uuid.uuid4().hex[:8]
    project_dir = GENERATED / f"{req.project_name}_{pid}"
    project_dir.mkdir(parents=True, exist_ok=True)

    created_files = []
    # 3) generate code for each task
    for t in tasks:
        res = generate_code_for_task(t, str(project_dir))
        created_files.extend(res["created_files"])

    # 4) generate tests
    tests = generate_tests_for_project(str(project_dir))

    return {"project_path": str(project_dir), "created_files": created_files, "tests": tests, "tasks": tasks}

@app.post("/test")
def test_project(path: str):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Project not found")
    code, output = run_tests(path, timeout=10)
    return {"exit_code": code, "output": output}