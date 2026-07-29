"""
ReAct (Reason + Act) agent using LangGraph.

Graph structure:
  reason_node  <----+
       |            |
  route_decision    |
       |            |
  tool_node --------+  (loops back if more steps needed)
       |
      END  (when LLM says FINAL ANSWER)

The LLM reasons at each step:
  - Thought: what do I need to do?
  - Action: which tool to call?
  - Action Input: what to pass to the tool?
After observing the tool result it loops back to reason again.
When it has enough information it outputs FINAL ANSWER.
"""
from typing import TypedDict, Annotated
import operator
import re
import ollama
from langgraph.graph import StateGraph, END
from app.core.tools import run_tool, get_tool_descriptions, TOOLS
from app.core.config import settings


# ── State ──────────────────────────────────────────────────────────────────

class AgentState(TypedDict):
    input: str
    steps: Annotated[list[dict], operator.add]   # accumulate steps
    iterations: int
    final_answer: str


# ── Prompt ─────────────────────────────────────────────────────────────────

def _build_prompt(question: str, steps: list[dict]) -> str:
    tool_desc = get_tool_descriptions()
    history = ""
    for step in steps:
        history += f"\nThought: {step.get('thought', '')}"
        if step.get("tool"):
            history += f"\nAction: {step['tool']}"
            history += f"\nAction Input: {step['tool_input']}"
            history += f"\nObservation: {step['observation']}"

    return f"""You are a helpful AI assistant that solves problems step by step using tools.

Available tools:
{tool_desc}

To use a tool, respond in this EXACT format:
Thought: <your reasoning>
Action: <tool_name>
Action Input: <input for the tool>

When you have enough information to answer, respond:
Thought: I now have the information needed.
Final Answer: <your complete answer>

Question: {question}
{history}
Thought:"""


# ── Nodes ──────────────────────────────────────────────────────────────────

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
        text = f"Final Answer: I encountered an error: {e}"

    # Parse LLM output
    thought = ""
    tool_name = ""
    tool_input = ""
    final_answer = ""

    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("Thought:"):
            thought = line[len("Thought:"):].strip()
        elif line.startswith("Action:"):
            tool_name = line[len("Action:"):].strip()
        elif line.startswith("Action Input:"):
            tool_input = line[len("Action Input:"):].strip()
        elif line.startswith("Final Answer:"):
            final_answer = line[len("Final Answer:"):].strip()
            # Grab any continuation lines
            for cont in lines[i + 1:]:
                if cont.strip():
                    final_answer += " " + cont.strip()
            break

    step = {"thought": thought, "tool": tool_name, "tool_input": tool_input,
            "observation": "", "final_answer": final_answer}
    return {"steps": [step], "iterations": state["iterations"] + 1,
            "final_answer": final_answer}


def tool_node(state: AgentState) -> dict:
    """Execute the tool chosen by the LLM and record the observation."""
    last_step = state["steps"][-1]
    tool_name = last_step.get("tool", "").strip()
    tool_input = last_step.get("tool_input", "").strip()

    observation = run_tool(tool_name, tool_input)
    # Update the last step with the observation
    updated_step = {**last_step, "observation": observation}
    # Replace last step
    all_steps = state["steps"][:-1] + [updated_step]
    return {"steps": all_steps}


def should_continue(state: AgentState) -> str:
    """Route: use tool, end, or force-stop if max iterations reached."""
    last_step = state["steps"][-1] if state["steps"] else {}

    if last_step.get("final_answer"):
        return "end"
    if state["iterations"] >= settings.MAX_ITERATIONS:
        return "end"
    if last_step.get("tool") and last_step["tool"] in TOOLS:
        return "tool"
    # LLM didn't output a valid action — treat current thought as final answer
    return "end"


# ── Graph ──────────────────────────────────────────────────────────────────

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
    graph.add_edge("tool", "reason")   # loop back after tool use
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
    result = agent.invoke({
        "input": question,
        "steps": [],
        "iterations": 0,
        "final_answer": "",
    })

    # Build clean steps for the UI
    clean_steps = []
    for s in result["steps"]:
        if s.get("thought") or s.get("tool"):
            clean_steps.append({
                "thought": s.get("thought", ""),
                "tool": s.get("tool", ""),
                "tool_input": s.get("tool_input", ""),
                "observation": s.get("observation", "")[:500],  # truncate long obs
            })

    final = result.get("final_answer", "")
    if not final and clean_steps:
        final = clean_steps[-1].get("thought", "No answer produced.")

    return {
        "answer": final,
        "steps": clean_steps,
        "iterations": result.get("iterations", 0),
    }
