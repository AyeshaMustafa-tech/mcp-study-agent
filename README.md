# MCP Study Task Agent

## Purpose
An AI assistant that manages study tasks through plain language. It shows how an AI agent uses
the Model Context Protocol (MCP) to reach a FastAPI backend through REST APIs.

## Features
- Add, list and complete tasks by chatting
- Custom MCP server with three tools: add_task, list_tasks, complete_task
- MCP client connected to a Groq-hosted LLM agent
- FastAPI REST API (interactive docs at /docs)
- Simple web page showing the reply and which tools were used

## How it works
Browser -> FastAPI /api/chat -> Agent (MCP client) -> MCP server -> REST API /api/tasks

## Run locally
    pip install -r requirements.txt
    copy .env.example .env     (macOS/Linux: cp), then add your Groq key
    uvicorn main:app --reload --port 8000

## Deploy on Render (Web Service)
- Build command: pip install -r requirements.txt
- Start command: uvicorn main:app --host 0.0.0.0 --port $PORT
- Environment variable: GROQ_API_KEY

## Limitations
Tasks are stored in memory, so they reset when the server restarts. There is no login,
so all visitors share one list.
"# mcp-study-agent" 
