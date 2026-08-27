"""Agentic loop: Groq decides which tools to call, we execute them, feed results back."""
import json
import logging
from typing import List, Dict, Any

from sqlalchemy.orm import Session

from app.ai.groq_client import chat_completion
from app.ai.prompts import CHAT_SYSTEM_PROMPT
from app.ai.tools import TOOL_SCHEMAS, execute_tool

logger = logging.getLogger(__name__)

MAX_ITERATIONS = 6


def run_agent(db: Session, user_message: str, history: List[Dict[str, str]] = None) -> Dict[str, Any]:
    messages: List[Dict[str, str]] = [{"role": "system", "content": CHAT_SYSTEM_PROMPT}]
    if history:
        messages.extend(history[-10:])  # cap context window
    messages.append({"role": "user", "content": user_message})

    trace: List[Dict[str, Any]] = []
    content = ""

    for iteration in range(MAX_ITERATIONS):
        logger.debug(f"Agent iteration {iteration + 1}")
        resp = chat_completion(messages=messages, tools=TOOL_SCHEMAS)
        content = resp["content"] or ""
        tool_calls = resp["tool_calls"]

        assistant_msg: Dict[str, Any] = {"role": "assistant", "content": content}
        if tool_calls:
            assistant_msg["tool_calls"] = [
                {"id": tc["id"], "type": "function",
                 "function": {"name": tc["name"], "arguments": tc["arguments"]}}
                for tc in tool_calls
            ]
        messages.append(assistant_msg)
        trace.append({"step": "assistant", "content": content, "tool_calls": tool_calls})

        if not tool_calls:
            return {"answer": content, "trace": trace}

        for tc in tool_calls:
            result = execute_tool(db, tc["name"], tc["arguments"])
            messages.append({
                "role": "tool",
                "tool_call_id": tc["id"],
                "content": json.dumps(result, default=str),
            })
            trace.append({"step": "tool", "name": tc["name"],
                          "arguments": tc["arguments"], "result": result})

    return {"answer": content or "(max iterations reached)", "trace": trace}