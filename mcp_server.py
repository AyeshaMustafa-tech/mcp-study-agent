"""MCP server: each tool calls one REST endpoint of the FastAPI backend."""
import os

import httpx
from mcp.server.fastmcp import FastMCP

API = os.getenv("API_URL", f"http://127.0.0.1:{os.getenv('PORT', '8000')}/api")
mcp = FastMCP("study-tasks")


def call(method: str, path: str, **kwargs):
    r = httpx.request(method, API + path, timeout=20, **kwargs)
    return r.json()


@mcp.tool()
def add_task(title: str, due: str) -> dict:
    """Add a study task. due must be in YYYY-MM-DD format."""
    return call("POST", "/tasks", json={"title": title, "due": due})


@mcp.tool()
def list_tasks() -> list:
    """List all study tasks with their ids, due dates and status."""
    return call("GET", "/tasks")


@mcp.tool()
def complete_task(task_id: int) -> dict:
    """Mark a task as done using its id."""
    return call("PUT", f"/tasks/{task_id}/done")


if __name__ == "__main__":
    mcp.run()   # stdio transport
