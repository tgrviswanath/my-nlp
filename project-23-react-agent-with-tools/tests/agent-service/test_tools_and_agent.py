"""Unit tests for calculator + structured JSON tool-calling parser."""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "agent-service"))

from app.core.tools import calculator, run_tool, get_tool_schemas
from app.core.agent import parse_llm_decision


def test_calculator_power():
    assert calculator("2**16") == "65536"


def test_calculator_sqrt():
    assert calculator("sqrt(1764)") == "42.0"


def test_run_tool_structured_calculator():
    out = run_tool("calculator", arguments={"expression": "2**10"})
    assert out == "1024"


def test_run_tool_legacy_string():
    out = run_tool("calculator", "3+5")
    assert out == "8"


def test_tool_schemas_include_calculator():
    schemas = get_tool_schemas()
    names = [s["function"]["name"] for s in schemas]
    assert "calculator" in names
    assert "web_search" in names


def test_parse_json_tool_call():
    text = """
    {"thought": "Need math", "tool_call": {"name": "calculator", "arguments": {"expression": "2**8"}}}
    """
    parsed = parse_llm_decision(text)
    assert parsed["protocol"] == "json"
    assert parsed["tool"] == "calculator"
    assert parsed["tool_args"]["expression"] == "2**8"
    assert parsed["final_answer"] == ""


def test_parse_json_final_answer():
    text = '{"thought": "Done", "final_answer": "The result is 256"}'
    parsed = parse_llm_decision(text)
    assert parsed["final_answer"] == "The result is 256"
    assert parsed["tool"] == ""


def test_parse_legacy_action_format():
    text = """Thought: use calc
Action: calculator
Action Input: 10+5
"""
    parsed = parse_llm_decision(text)
    assert parsed["protocol"] == "legacy"
    assert parsed["tool"] == "calculator"
    assert parsed["tool_input"] == "10+5"


def test_agent_run_with_mocked_ollama():
    """End-to-end graph: JSON tool call -> calculator -> final answer."""
    from unittest.mock import patch
    from app.core import agent as agent_mod

    # Reset compiled graph so patched reason path is clean
    agent_mod._agent = None

    responses = [
        {
            "message": {
                "content": '{"thought":"calc","tool_call":{"name":"calculator","arguments":{"expression":"2**16"}}}'
            }
        },
        {
            "message": {
                "content": '{"thought":"done","final_answer":"65536"}'
            }
        },
    ]

    with patch("app.core.agent.ollama.chat", side_effect=responses):
        result = agent_mod.run("What is 2 to the power of 16?")

    assert result["answer"] == "65536"
    assert result["iterations"] >= 2
    tools_used = [s["tool"] for s in result["steps"] if s.get("tool")]
    assert "calculator" in tools_used
    # Observation from calculator
    calc_step = next(s for s in result["steps"] if s.get("tool") == "calculator")
    assert "65536" in calc_step["observation"]
