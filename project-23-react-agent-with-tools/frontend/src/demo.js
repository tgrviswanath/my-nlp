/**
 * Static demo responses for GitHub Pages (no FastAPI / Ollama available).
 * Used when the live API is unreachable or REACT_APP_DEMO_MODE=true.
 */

export function isDemoMode() {
  if (process.env.REACT_APP_DEMO_MODE === "true") return true;
  if (process.env.REACT_APP_DEMO_MODE === "false") return false;
  // Auto-demo on GitHub Pages hostnames
  if (typeof window !== "undefined") {
    return window.location.hostname.endsWith("github.io");
  }
  return false;
}

export function demoChat(question) {
  const q = (question || "").toLowerCase();

  if (q.includes("date") || q.includes("today")) {
    const now = new Date().toLocaleString();
    return {
      answer: `Today is ${now}.`,
      iterations: 2,
      steps: [
        {
          thought: "User asked for the current date — use get_current_date.",
          tool: "get_current_date",
          tool_args: {},
          tool_input: "",
          observation: now,
          protocol: "json",
        },
        {
          thought: "I have the date from the tool.",
          tool: "",
          tool_input: "",
          observation: "",
          protocol: "json",
        },
      ],
    };
  }

  if (q.includes("power") || q.includes("2**") || q.includes("calculate") || q.includes("square root") || q.includes("sqrt")) {
    const expr = q.includes("1764") || q.includes("square root")
      ? "sqrt(1764)"
      : q.includes("20")
        ? "2**20"
        : "2**16";
    const value = expr === "sqrt(1764)" ? "42.0" : expr === "2**20" ? "1048576" : "65536";
    return {
      answer: `The result of ${expr} is ${value}.`,
      iterations: 2,
      steps: [
        {
          thought: "This is a math question — call the calculator tool with structured args.",
          tool: "calculator",
          tool_args: { expression: expr },
          tool_input: expr,
          observation: value,
          protocol: "json",
        },
        {
          thought: "Calculator returned the value; format the final answer.",
          tool: "",
          tool_input: "",
          observation: "",
          protocol: "json",
        },
      ],
    };
  }

  if (q.includes("search") || q.includes("llm") || q.includes("news")) {
    return {
      answer:
        "Demo mode: live web search needs the agent-service + DuckDuckGo. " +
        "Locally, the agent would call web_search and summarize top results about LLMs.",
      iterations: 2,
      steps: [
        {
          thought: "Need current information — use web_search.",
          tool: "web_search",
          tool_args: { query: "latest LLM releases" },
          tool_input: "latest LLM releases",
          observation:
            "[Demo] Example result: New open-weight LLM releases continue in 2025–26…\nSource: https://example.com",
          protocol: "json",
        },
      ],
    };
  }

  return {
    answer:
      "This is the GitHub Pages static demo. The full ReAct agent (LangGraph + Ollama + tools) " +
      "runs locally or on a cloud host with the FastAPI backend. Try: “Calculate 2 to the power of 16”.",
    iterations: 1,
    steps: [
      {
        thought: "No live API — return a helpful demo explanation.",
        tool: "",
        tool_input: "",
        observation: "",
        protocol: "json",
      },
    ],
  };
}

export function demoAddDoc() {
  return { chunks_added: 3, total_chunks: 3 };
}
