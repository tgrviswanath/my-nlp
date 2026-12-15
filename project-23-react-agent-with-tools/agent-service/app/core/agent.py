"""
ReAct (Reason + Act) agent using LangGraph.

Primary protocol: structured JSON tool calls (function-calling style).
Legacy fallback: Thought / Action / Action Input text parsing.

Graph:
  reason_node  <----+
       |            |
  route_decision    |
       |            |
  tool_node --------+
       |
      END
"""
from __future__ import annotations

import json
import re
from typing import Any, TypedDict

import ollama
from langgraph.graph import END, StateGraph

from app.core.config import settings
from app.core.tools import TOOLS, get_tool_descriptions, get_tool_schemas, run_tool


class AgentState(TypedDict):
    input: str
    steps: list[dict]
    iterations: int
    final_answer: str


def _build_prompt(question: str, steps: list[dict]) -> str:
    tool_desc = get_tool_descriptions()
    schemas = json.dumps(get_tool_schemas(), indent=2)
    history = ""
    for step in steps:
        history += f"\nThought: {step.get('thought', '')}"
        if step.get("tool"):
            history += f"\nTool call: {json.dumps({'name': step['tool'], 'arguments': step.get('tool_args') or step.get('tool_input', '')})}"
            history += f"\nObservation: {step.get('observation', '')}"

    return f"""You are a helpful AI assistant that solves problems step by step using tools.

Available tools:
{tool_desc}

Tool schemas (function-calling style):
{schemas}

Respond with ONE JSON object only (no markdown fences), using exactly one of these shapes:

1) Call a tool:
{{"thought": "<reasoning>", "tool_call": {{"name": "<tool_name>", "arguments": {{...}}}}}}

2) Finished:
{{"thought": "<reasoning>", "final_answer": "<complete answer>"}}

Rules:
- Use only tool names from the schemas above.
- Put tool parameters inside "arguments" as a JSON object matching the schema.
- Do not invent tools.

Question: {question}
{history}
"""


def _extract_json(text: str) -> dict | None:
    """Parse a JSON object from model output (raw or fenced)."""
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    try:
        data = json.loads(text)
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        pass
    # Find first {...} block
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
        return data if isinstance(data, dict) else None
    except json.JSONDecodeError:
        return None


def _parse_legacy(text: str) -> dict:
    """Fallback parser for Thought/Action/Action Input / Final Answer."""
    thought = ""
    tool_name = ""
    tool_input = ""
    final_answer = ""

    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("Thought:"):
            thought = line[len("Thought:") :].strip()
        elif line.startswith("Action:"):
            tool_name = line[len("Action:") :].strip()
        elif line.startswith("Action Input:"):
            tool_input = line[len("Action Input:") :].strip()
        elif line.startswith("Final Answer:"):
            final_answer = line[len("Final Answer:") :].strip()
            for cont in lines[i + 1 :]:
                if cont.strip():
                    final_answer += " " + cont.strip()
            break

    return {
        "thought": thought,
        "tool": tool_name,
        "tool_input": tool_input,
        "tool_args": None,
        "final_answer": final_answer,
        "protocol": "legacy",
    }


def parse_llm_decision(text: str) -> dict:
    """
    Parse structured JSON tool call or legacy ReAct text.

    Returns keys: thought, tool, tool_input, tool_args, final_answer, protocol
    """
    data = _extract_json(text)
    if data:
        thought = str(data.get("thought", "")).strip()
        final_answer = data.get("final_answer")
        if final_answer is not None and str(final_answer).strip():
            return {
                "thought": thought,
                "tool": "",
                "tool_input": "",
                "tool_args": None,
                "final_answer": str(final_answer).strip(),
                "protocol": "json",
            }

        tool_call = data.get("tool_call") or data.get("function_call") or {}
        if isinstance(tool_call, dict) and tool_call.get("name"):
            name = str(tool_call.get("name", "")).strip()
            args: Any = tool_call.get("arguments", {})
            if isinstance(args, str):
                try:
                    args = json.loads(args)
                except json.JSONDecodeError:
                    args = {"value": args}
            # Display string for UI
            if isinstance(args, dict):
                tool_input = next(
                    (str(v) for v in args.values() if v is not None and str(v) != ""),
                    json.dumps(args),
                )
            else:
                tool_input = str(args)
            return {
                "thought": thought,
                "tool": name,
                "tool_input": tool_input,
                "tool_args": args if isinstance(args, dict) else {"value": args},
                "final_answer": "",
                "protocol": "json",
            }

        # Bare {"name","arguments"} style
        if data.get("name") and data.get("name") in TOOLS:
            args = data.get("arguments", {})
            return {
                "thought": thought,
                "tool": str(data["name"]),
                "tool_input": json.dumps(args) if not isinstance(args, str) else args,
                "tool_args": args if isinstance(args, dict) else {"value": args},
                "final_answer": "",
                "protocol": "json",
            }

    return _parse_legacy(text)


def reason_node(state: AgentState) -> dict:
    """Call the LLM to reason and decide next action."""
    prompt = _build_prompt(state["input"], state["steps"])
    try:
        resp = ollama.chat(
            model=settings.OLLAMA_MODEL,
            messages=[{"role": "user", "content": prompt}],
            options={"temperature": 0.1},
        )
        text = resp["message"]["content"].strip()
    except Exception as e:
        text = json.dumps(
            {
                "thought": "LLM error",
                "final_answer": f"I encountered an error: {e}",
            }
        )

    parsed = parse_llm_decision(text)
    step = {
        "thought": parsed["thought"],
        "tool": parsed["tool"],
        "tool_input": parsed["tool_input"],
        "tool_args": parsed.get("tool_args"),
        "observation": "",
        "final_answer": parsed["final_answer"],
        "protocol": parsed.get("protocol", "json"),
    }
    return {
        "steps": state["steps"] + [step],
        "iterations": state["iterations"] + 1,
        "final_answer": parsed["final_answer"],
    }


def tool_node(state: AgentState) -> dict:
    """Execute the tool chosen by the LLM and record the observation."""
    last_step = state["steps"][-1]
    tool_name = last_step.get("tool", "").strip()
    tool_args = last_step.get("tool_args")
    tool_input = last_step.get("tool_input", "").strip()

    observation = run_tool(tool_name, tool_input, arguments=tool_args)
    updated_step = {**last_step, "observation": observation}
    return {"steps": state["steps"][:-1] + [updated_step]}


def should_continue(state: AgentState) -> str:
    """Route: use tool, end, or force-stop if max iterations reached."""
    last_step = state["steps"][-1] if state["steps"] else {}

    if last_step.get("final_answer"):
        return "end"
    if state["iterations"] >= settings.MAX_ITERATIONS:
        return "end"
    if last_step.get("tool") and last_step["tool"] in TOOLS:
        return "tool"
    return "end"


def build_agent():
    graph = StateGraph(AgentState)
    graph.add_node("reason", reason_node)
    graph.add_node("tool", tool_node)
    graph.set_entry_point("reason")
    graph.add_conditional_edges(
        "reason",
        should_continue,
        {"tool": "tool", "end": END},
    )
    graph.add_edge("tool", "reason")
    return graph.compile()


_agent = None


def get_agent():
    global _agent
    if _agent is None:
        _agent = build_agent()
    return _agent


def run(question: str) -> dict:
    """Run the ReAct agent and return answer + reasoning trace."""
    agent = get_agent()
    result = agent.invoke(
        {
            "input": question,
            "steps": [],
            "iterations": 0,
            "final_answer": "",
        }
    )

    clean_steps = []
    for s in result["steps"]:
        if s.get("thought") or s.get("tool"):
            clean_steps.append(
                {
                    "thought": s.get("thought", ""),
                    "tool": s.get("tool", ""),
                    "tool_input": s.get("tool_input", ""),
                    "tool_args": s.get("tool_args"),
                    "observation": (s.get("observation") or "")[:500],
                    "protocol": s.get("protocol", ""),
                }
            )

    final = result.get("final_answer", "")
    if not final and clean_steps:
        final = clean_steps[-1].get("thought", "No answer produced.")

    return {
        "answer": final,
        "steps": clean_steps,
        "iterations": result.get("iterations", 0),
    }
