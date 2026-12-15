# Project 23 - ReAct Agent with Tools

A true agentic AI system using LangGraph ReAct pattern. The agent reasons step by step,
decides which tool to use, observes the result, and loops until it has a complete answer.

## Architecture

```
Frontend :3000  ->  Backend :8000  ->  Agent Service :8001
  React/MUI         FastAPI/httpx      LangGraph ReAct + Ollama + Tools
```

## What Makes This Different from Projects 14 & 18

| Feature              | Project 14/18 (Linear) | Project 23 (ReAct)           |
|----------------------|------------------------|------------------------------|
| LangGraph graph      | A -> B -> END          | reason -> tool -> reason loop|
| Tool selection       | Always retrieves        | LLM chooses which tool       |
| Loops                | No                      | Yes - loops until done       |
| Multi-step reasoning | No                      | Yes                          |
| Stopping condition   | Fixed                   | LLM decides "Final Answer"   |

## Available Tools

| Tool             | What it does                          |
|------------------|---------------------------------------|
| web_search       | DuckDuckGo search (no API key needed) |
| calculator       | Safe math expression evaluator        |
| document_lookup  | Semantic search over loaded docs      |
| get_current_date | Returns current date and time         |
| summarize        | Summarizes long text                  |

## Prerequisites

```bash
# Install Ollama: https://ollama.ai
ollama pull llama3.2
ollama serve   # starts at http://localhost:11434
```

## Local Run

```bash
# Terminal 1 - Agent Service
cd agent-service
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001

# Verify: http://localhost:8001/health  -> {"status":"ok"}
# API docs: http://localhost:8001/docs

# Terminal 2 - Backend
cd backend
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# Terminal 3 - Frontend
cd frontend
npm install
npm start
# Opens at http://localhost:3000
```

## Docker

```bash
# Ollama must be running on host first
docker-compose up --build
```

## API

```
POST /api/v1/chat   { message, session_id }
  -> { answer, steps: [{thought, tool, tool_input, observation}], iterations }

POST /api/v1/docs   { text, source }
  -> { chunks_added, total_chunks }

GET  /api/v1/tools
  -> { tools: [{name, description}] }

GET  /api/v1/stats
  -> { total_chunks, total_docs, index_ready }
```

## Example Queries to Try

- "What is today's date?"
- "Calculate 2 to the power of 20"
- "Search the web for the latest LLM releases"
- "What is the square root of 1764?"
- First add a document, then ask questions about it

## Structured Tool Calling (JSON)

The agent prefers **function-calling style JSON** (interview-relevant):

```json
{"thought": "Need math", "tool_call": {"name": "calculator", "arguments": {"expression": "2**16"}}}
```

```json
{"thought": "Done", "final_answer": "65536"}
```

Legacy `Thought:` / `Action:` / `Action Input:` text is still accepted as a fallback.
`GET /api/v1/tools` returns OpenAI-style `function_calling_schemas`.

## Key Concepts Demonstrated

- ReAct (Reason + Act + Observe) loop
- LangGraph with conditional edges and cycles
- Structured JSON tool calls (+ legacy text fallback)
- Multi-step reasoning trace visible in UI
- Agent stopping condition (`final_answer`)
- FAISS knowledge base for document Q&A

## Tests

```bash
# Agent service (calculator + JSON parser + mocked ReAct loop)
cd agent-service
pip install -r requirements.txt pytest
pytest ../tests/agent-service -v

# Backend gateway
cd backend
pip install -r requirements.txt pytest httpx
pytest ../tests/backend -v
```
