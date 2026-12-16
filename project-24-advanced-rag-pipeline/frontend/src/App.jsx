import React, { useState, useEffect } from "react";
import {
  Container, Typography, TextField, Button, Box, Paper,
  Select, MenuItem, FormControl, InputLabel, Chip,
  Tab, Tabs, Alert, CircularProgress, Divider, Switch,
  FormControlLabel, Grid
} from "@mui/material";
import axios from "axios";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";
const API_KEY = process.env.REACT_APP_API_KEY || "dev-rag-key";

const api = axios.create({
  baseURL: API,
  headers: { "X-API-Key": API_KEY },
});

const STRATEGIES = [
  { value: "hybrid", label: "Hybrid (BM25 + Chroma + RRF)", color: "primary" },
  { value: "hyde", label: "HyDE (Hypothetical Doc)", color: "secondary" },
  { value: "multi_query", label: "Multi-Query Expansion", color: "success" },
  { value: "agentic", label: "Agentic RAG (Self-Correcting)", color: "warning" },
];

function SourceCard({ sources }) {
  if (!sources?.length) return null;
  return (
    <Box sx={{ mt: 1 }}>
      <Typography variant="caption" color="text.secondary">
        Sources ({sources.length})
      </Typography>
      {sources.map((s, i) => (
        <Paper key={i} variant="outlined" sx={{ p: 1, mt: 0.5, bgcolor: "#fafafa" }}>
          <Box sx={{ display: "flex", gap: 1, mb: 0.5 }}>
            <Chip label={s.method || "retrieved"} size="small" />
            <Chip label={`score: ${(s.score || 0).toFixed(3)}`} size="small" variant="outlined" />
            <Chip label={s.source || "doc"} size="small" variant="outlined" />
          </Box>
          <Typography variant="caption">{s.text}</Typography>
        </Paper>
      ))}
    </Box>
  );
}

function parseSseBlocks(buffer) {
  const events = [];
  const parts = buffer.split("\n\n");
  const rest = parts.pop() || "";
  for (const block of parts) {
    if (!block.trim()) continue;
    let event = "message";
    const dataLines = [];
    for (const line of block.split("\n")) {
      if (line.startsWith("event:")) event = line.slice(6).trim();
      else if (line.startsWith("data:")) dataLines.push(line.slice(5).trim());
    }
    events.push({ event, data: dataLines.join("\n") });
  }
  return { events, rest };
}

export default function App() {
  const [tab, setTab] = useState(0);
  const [question, setQuestion] = useState("");
  const [strategy, setStrategy] = useState("hybrid");
  const [useRerank, setUseRerank] = useState(true);
  const [useStream, setUseStream] = useState(true);
  const [result, setResult] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);
  const [docText, setDocText] = useState("");
  const [stats, setStats] = useState(null);
  const [ingestMsg, setIngestMsg] = useState("");

  useEffect(() => {
    api.get("/api/v1/rag/stats").then(r => setStats(r.data)).catch(() => {});
  }, [ingestMsg]);

  const queryNonStream = async () => {
    const r = await api.post("/api/v1/rag/query", {
      question, strategy, rerank: useRerank,
    });
    setResult(r.data);
  };

  const queryStream = async () => {
    setResult({ answer: "", sources: [], strategy, streaming: true });
    const res = await fetch(`${API}/api/v1/rag/query/stream`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-API-Key": API_KEY,
      },
      body: JSON.stringify({ question, strategy, rerank: useRerank }),
    });

    if (!res.ok) {
      const detail = await res.text();
      throw new Error(detail || `HTTP ${res.status}`);
    }

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let answer = "";
    let meta = { strategy, sources: [] };

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const parsed = parseSseBlocks(buffer);
      buffer = parsed.rest;

      for (const { event, data } of parsed.events) {
        if (event === "meta") {
          meta = JSON.parse(data);
          setResult({
            ...meta,
            answer,
            streaming: true,
          });
        } else if (event === "token") {
          answer += JSON.parse(data);
          setResult({
            ...meta,
            answer,
            streaming: true,
          });
        } else if (event === "error") {
          throw new Error(JSON.parse(data));
        } else if (event === "done") {
          setResult({
            ...meta,
            answer,
            streaming: false,
          });
        }
      }
    }

    setResult(prev => ({ ...(prev || meta), answer, streaming: false }));
  };

  const query = async () => {
    if (!question.trim()) return;
    setLoading(true);
    setResult(null);
    try {
      if (useStream) await queryStream();
      else await queryNonStream();
    } catch (e) {
      setResult({ error: e.response?.data?.detail || e.message });
    } finally {
      setLoading(false);
    }
  };

  const compare = async () => {
    if (!question.trim()) return;
    setLoading(true);
    setComparison(null);
    try {
      const r = await api.post("/api/v1/rag/compare", { question });
      setComparison(r.data);
    } catch (e) {
      setComparison({ error: e.response?.data?.detail || e.message });
    } finally {
      setLoading(false);
    }
  };

  const addDoc = async () => {
    if (!docText.trim()) return;
    try {
      const r = await api.post("/api/v1/rag/ingest", {
        text: docText, source: "user-doc",
      });
      setIngestMsg(
        `Added ${r.data.chunks_added} chunks. Total: ${r.data.total_chunks}` +
        (r.data.persisted ? " (persisted to disk)" : "")
      );
      setDocText("");
    } catch (e) {
      setIngestMsg(e.response?.data?.detail || "Failed to add document.");
    }
  };

  const EXAMPLES = [
    "What is the main topic of the documents?",
    "Summarize the key points",
    "What are the most important findings?",
  ];

  return (
    <Container maxWidth="lg" sx={{ mt: 3, mb: 6 }}>
      <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center", mb: 2 }}>
        <Typography variant="h4" fontWeight="bold">Advanced RAG Pipeline</Typography>
        {stats && (
          <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap" }}>
            <Chip label={`${stats.total_docs} docs`} size="small" />
            <Chip label={`${stats.total_chunks} chunks`} size="small" variant="outlined" />
            {stats.vector_backend && (
              <Chip label={stats.vector_backend} size="small" color="primary" variant="outlined" />
            )}
            {stats.persisted && <Chip label="persisted" size="small" color="success" />}
          </Box>
        )}
      </Box>

      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 2 }}>
        <Tab label="Query" />
        <Tab label="Compare Strategies" />
        <Tab label="Add Documents" />
      </Tabs>

      {tab === 0 && (
        <Box>
          <Box sx={{ display: "flex", gap: 1, mb: 1, flexWrap: "wrap" }}>
            {EXAMPLES.map(ex => (
              <Chip key={ex} label={ex} size="small" variant="outlined"
                clickable onClick={() => setQuestion(ex)} />
            ))}
          </Box>
          <Box sx={{ display: "flex", gap: 1, mb: 1 }}>
            <TextField fullWidth label="Your question" value={question}
              onChange={e => setQuestion(e.target.value)}
              onKeyDown={e => e.key === "Enter" && query()} />
            <FormControl sx={{ minWidth: 200 }}>
              <InputLabel>Strategy</InputLabel>
              <Select value={strategy} label="Strategy"
                onChange={e => setStrategy(e.target.value)}>
                {STRATEGIES.map(s => (
                  <MenuItem key={s.value} value={s.value}>{s.label}</MenuItem>
                ))}
              </Select>
            </FormControl>
            <Button variant="contained" onClick={query}
              disabled={loading || !question.trim()}>
              {loading ? <CircularProgress size={20} /> : "Query"}
            </Button>
          </Box>
          <Box sx={{ display: "flex", gap: 2, flexWrap: "wrap" }}>
            <FormControlLabel control={<Switch checked={useRerank}
              onChange={e => setUseRerank(e.target.checked)} />}
              label="CrossEncoder Re-ranking" />
            <FormControlLabel control={<Switch checked={useStream}
              onChange={e => setUseStream(e.target.checked)} />}
              label="Stream answer (SSE)" />
          </Box>

          {result && (
            <Paper sx={{ p: 2, mt: 2 }}>
              {result.error ? <Alert severity="error">{String(result.error)}</Alert> : (
                <>
                  <Typography variant="body1" sx={{ mb: 1, whiteSpace: "pre-wrap" }}>
                    {result.answer}
                    {result.streaming && <CircularProgress size={14} sx={{ ml: 1 }} />}
                  </Typography>
                  <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap", mb: 1 }}>
                    <Chip label={`Strategy: ${result.strategy}`} size="small" color="primary" />
                    {result.reranked && <Chip label="Re-ranked" size="small" color="success" />}
                    {result.streaming && <Chip label="Streaming…" size="small" color="info" />}
                    {result.retries > 0 && <Chip label={`Retried ${result.retries}x`} size="small" color="warning" />}
                    {result.rewritten_question && (
                      <Chip label={`Rewritten: "${result.rewritten_question}"`} size="small" variant="outlined" />
                    )}
                  </Box>
                  {result.hypothetical_doc && (
                    <Alert severity="info" sx={{ mb: 1 }}>
                      <Typography variant="caption">HyDE doc: {result.hypothetical_doc}</Typography>
                    </Alert>
                  )}
                  {result.queries_used && (
                    <Alert severity="info" sx={{ mb: 1 }}>
                      <Typography variant="caption">Queries: {result.queries_used.join(" | ")}</Typography>
                    </Alert>
                  )}
                  <SourceCard sources={result.sources} />
                </>
              )}
            </Paper>
          )}
        </Box>
      )}

      {tab === 1 && (
        <Box>
          <Box sx={{ display: "flex", gap: 1, mb: 2 }}>
            <TextField fullWidth label="Question to compare across all strategies"
              value={question} onChange={e => setQuestion(e.target.value)} />
            <Button variant="contained" onClick={compare}
              disabled={loading || !question.trim()}>
              {loading ? <CircularProgress size={20} /> : "Compare All"}
            </Button>
          </Box>
          {comparison?.error && <Alert severity="error">{String(comparison.error)}</Alert>}
          {comparison?.comparison && (
            <Grid container spacing={2}>
              {Object.entries(comparison.comparison).map(([strat, data]) => (
                <Grid item xs={12} md={4} key={strat}>
                  <Paper sx={{ p: 2, height: "100%" }}>
                    <Chip label={strat} color="primary" sx={{ mb: 1 }} />
                    {data.error ? (
                      <Alert severity="error">{data.error}</Alert>
                    ) : (
                      <>
                        <Typography variant="body2">{data.answer}</Typography>
                        <Divider sx={{ my: 1 }} />
                        <Typography variant="caption" color="text.secondary">
                          {data.sources?.length || 0} sources retrieved
                        </Typography>
                      </>
                    )}
                  </Paper>
                </Grid>
              ))}
            </Grid>
          )}
        </Box>
      )}

      {tab === 2 && (
        <Box>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
            Add text documents to the knowledge base. Chunks are embedded and saved
            under <code>rag-service/indexes/</code> so they survive restarts.
          </Typography>
          <TextField fullWidth multiline rows={6}
            label="Paste document text here"
            value={docText} onChange={e => setDocText(e.target.value)}
            sx={{ mb: 1 }} />
          <Button variant="contained" onClick={addDoc} disabled={!docText.trim()}>
            Add to Knowledge Base
          </Button>
          {ingestMsg && (
            <Alert
              severity={String(ingestMsg).toLowerCase().includes("fail") || String(ingestMsg).includes("Invalid") ? "error" : "success"}
              sx={{ mt: 1 }}
            >
              {ingestMsg}
            </Alert>
          )}
        </Box>
      )}
    </Container>
  );
}
