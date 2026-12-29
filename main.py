"""FastAPI backend: REST API for tasks + chat endpoint + website."""
from datetime import date
from itertools import count

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from agent import run_agent

app = FastAPI(title="MCP Study Task Agent")
tasks: dict[int, dict] = {}   # kept in memory: resets on restart
ids = count(1)


class Task(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    due: date


class Chat(BaseModel):
    message: str = Field(min_length=1, max_length=500)


@app.get("/")
def home():
    return FileResponse("static/index.html")


@app.get("/api/tasks")
def list_tasks():
    return sorted(tasks.values(), key=lambda t: t["due"])


@app.post("/api/tasks", status_code=201)
def add_task(task: Task):
    task_id = next(ids)
    tasks[task_id] = {"id": task_id, "title": task.title,
                      "due": task.due.isoformat(), "done": False}
    return tasks[task_id]


@app.put("/api/tasks/{task_id}/done")
def complete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(404, "Task not found")
    tasks[task_id]["done"] = True
    return tasks[task_id]


@app.post("/api/chat")
async def chat(body: Chat):
    try:
        return await run_agent(body.message)
    except Exception as e:
        print("Agent error:", repr(e))
        raise HTTPException(500, "Agent failed. Check the server logs and GROQ_API_KEY.")
