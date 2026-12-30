"""MCP client + AI agent: the LLM picks tools, the MCP server runs them."""
import json
import os
import sys
from datetime import date

from dotenv import load_dotenv
from groq import AsyncGroq
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")


async def run_agent(message: str) -> dict:
    llm = AsyncGroq()
    server = StdioServerParameters(command=sys.executable, args=["mcp_server.py"],
                                   env=dict(os.environ))
    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = [{"type": "function", "function": {
                "name": t.name, "description": t.description,
                "parameters": t.inputSchema}}
                for t in (await session.list_tools()).tools]
            messages = [
                {"role": "system", "content":
                    f"You are a study task assistant. Today is {date.today()}. "
                    "Use the tools for anything about tasks. Reply briefly in plain text."},
                {"role": "user", "content": message}]
            used = []
            for _ in range(5):   # limit on tool rounds
                res = await llm.chat.completions.create(
                    model=MODEL, messages=messages, tools=tools)
                msg = res.choices[0].message
                if not msg.tool_calls:
                    return {"reply": msg.content, "tools_used": used}
                messages.append({"role": "assistant", "content": msg.content or "",
                                 "tool_calls": [c.model_dump() for c in msg.tool_calls]})
                for c in msg.tool_calls:
                    args = json.loads(c.function.arguments or "{}")
                    result = await session.call_tool(c.function.name, args)
                    used.append(c.function.name)
                    messages.append({"role": "tool", "tool_call_id": c.id,
                                     "content": "\n".join(x.text for x in result.content
                                                          if x.type == "text") or "[]"})
            return {"reply": "Too many steps, please ask more simply.", "tools_used": used}
