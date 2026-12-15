import React, { useState, useRef, useEffect } from "react";
import {
  Container, Typography, TextField, Button, Box, Paper,
  Chip, Divider, CircularProgress, Accordion,
  AccordionSummary, AccordionDetails, Alert
} from "@mui/material";
import axios from "axios";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

function StepTrace({ steps }) {
  if (!steps || steps.length === 0) return null;
  return (
    <Box sx={{ mt: 1 }}>
      <Typography variant="caption" color="text.secondary">Reasoning trace ({steps.length} steps)</Typography>
      {steps.map((s, i) => (
        <Accordion key={i} disableGutters sx={{ mt: 0.5, bgcolor: "#f9f9f9" }}>
          <AccordionSummary>
            <Typography variant="caption">
              Step {i + 1} {s.tool ? `→ ${s.tool}` : "→ Final"}
            </Typography>
          </AccordionSummary>
          <AccordionDetails>
            {s.thought && <Typography variant="body2"><b>Thought:</b> {s.thought}</Typography>}
            {s.tool && <Typography variant="body2" sx={{ mt: 0.5 }}><b>Tool:</b> <Chip label={s.tool} size="small" color="primary" /></Typography>}
            {s.protocol && <Chip label={s.protocol} size="small" variant="outlined" sx={{ ml: 1 }} />}
            {s.tool_args && (
              <Typography variant="body2" sx={{ mt: 0.5 }}>
                <b>Args (JSON):</b> {JSON.stringify(s.tool_args)}
              </Typography>
            )}
            {s.tool_input && !s.tool_args && (
              <Typography variant="body2" sx={{ mt: 0.5 }}><b>Input:</b> {s.tool_input}</Typography>
            )}
            {s.observation && <Typography variant="body2" sx={{ mt: 0.5, whiteSpace: "pre-wrap" }}><b>Observation:</b> {s.observation}</Typography>}
          </AccordionDetails>
        </Accordion>
      ))}
    </Box>
  );
}

export default function App() {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [docText, setDocText] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: "smooth" }); }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;
    const question = input.trim();
    setInput("");
    setMessages(m => [...m, { role: "user", content: question }]);
    setLoading(true);
    try {
      const r = await axios.post(`${API}/api/v1/chat`, { message: question });
      setMessages(m => [...m, {
        role: "agent", content: r.data.answer,
        steps: r.data.steps, iterations: r.data.iterations
      }]);
    } catch (e) {
      setMessages(m => [...m, { role: "error", content: e.response?.data?.detail || e.message }]);
    } finally { setLoading(false); }
  };

  const addDoc = async () => {
    if (!docText.trim()) return;
    try {
      const r = await axios.post(`${API}/api/v1/docs`, { text: docText, source: "user-doc" });
      setDocText("");
      setMessages(m => [...m, { role: "system", content: `Document added: ${r.data.chunks_added} chunks indexed.` }]);
    } catch (e) {
      setMessages(m => [...m, { role: "error", content: "Failed to add document." }]);
    }
  };

  const EXAMPLES = [
    "What is today's date?",
    "Calculate 2 to the power of 16",
    "Search the web for latest news about LLMs",
    "What is the square root of 1764?",
  ];

  return (
    <Container maxWidth="md" sx={{ mt: 3, mb: 6 }}>
      <Typography variant="h4" fontWeight="bold" gutterBottom>ReAct Agent with Tools</Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Agent uses tools (web search, calculator, document lookup, date) to answer step by step.
      </Typography>

      {/* Example queries */}
      <Box sx={{ display: "flex", flexWrap: "wrap", gap: 1, mb: 2 }}>
        {EXAMPLES.map(ex => (
          <Chip key={ex} label={ex} size="small" variant="outlined" clickable
            onClick={() => setInput(ex)} />
        ))}
      </Box>

      {/* Chat window */}
      <Paper variant="outlined" sx={{ p: 2, minHeight: 350, maxHeight: 500, overflowY: "auto", mb: 2 }}>
        {messages.length === 0 && (
          <Typography color="text.secondary" align="center" sx={{ mt: 8 }}>
            Ask anything — the agent will reason and use tools to answer.
          </Typography>
        )}
        {messages.map((m, i) => (
          <Box key={i} sx={{ mb: 2 }}>
            {m.role === "user" && (
              <Box sx={{ display: "flex", justifyContent: "flex-end" }}>
                <Paper sx={{ p: 1.5, bgcolor: "#1976d2", color: "white", maxWidth: "75%" }}>
                  <Typography variant="body2">{m.content}</Typography>
                </Paper>
              </Box>
            )}
            {m.role === "agent" && (
              <Box sx={{ maxWidth: "90%" }}>
                <Paper sx={{ p: 1.5, bgcolor: "#f0f4ff" }}>
                  <Typography variant="body2">{m.content}</Typography>
                  {m.iterations && (
                    <Chip label={`${m.iterations} iteration${m.iterations > 1 ? "s" : ""}`}
                      size="small" sx={{ mt: 1 }} />
                  )}
                  <StepTrace steps={m.steps} />
                </Paper>
              </Box>
            )}
            {m.role === "system" && (
              <Alert severity="success" sx={{ py: 0 }}>{m.content}</Alert>
            )}
            {m.role === "error" && (
              <Alert severity="error" sx={{ py: 0 }}>{m.content}</Alert>
            )}
          </Box>
        ))}
        {loading && (
          <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
            <CircularProgress size={16} />
            <Typography variant="body2" color="text.secondary">Agent thinking...</Typography>
          </Box>
        )}
        <div ref={bottomRef} />
      </Paper>

      {/* Input */}
      <Box sx={{ display: "flex", gap: 1, mb: 3 }}>
        <TextField fullWidth variant="outlined" size="small"
          placeholder="Ask anything..." value={input}
          onChange={e => setInput(e.target.value)}
          onKeyDown={e => e.key === "Enter" && sendMessage()}
          disabled={loading} />
        <Button variant="contained" onClick={sendMessage} disabled={loading || !input.trim()}>
          Send
        </Button>
      </Box>

      <Divider sx={{ mb: 2 }}><Typography variant="caption">Add Document to Knowledge Base</Typography></Divider>

      {/* Document ingestion */}
      <Box sx={{ display: "flex", gap: 1 }}>
        <TextField fullWidth multiline rows={3} size="small"
          placeholder="Paste any text here to add it to the agent's knowledge base..."
          value={docText} onChange={e => setDocText(e.target.value)} />
        <Button variant="outlined" onClick={addDoc} disabled={!docText.trim()} sx={{ alignSelf: "flex-start" }}>
          Add Doc
        </Button>
      </Box>
    </Container>
  );
}
