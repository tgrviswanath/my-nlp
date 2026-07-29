import React, { useState, useEffect } from "react";
import {
  Container, Typography, TextField, Button, Box, Paper,
  Select, MenuItem, FormControl, InputLabel, Chip,
  Accordion, AccordionSummary, AccordionDetails,
  Tab, Tabs, Alert, CircularProgress, Divider, Switch,
  FormControlLabel, Grid
} from "@mui/material";
import axios from "axios";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

const STRATEGIES = [
  { value: "hybrid", label: "Hybrid (BM25 + FAISS + RRF)", color: "primary" },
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

export default function App() {
  const [tab, setTab] = useState(0);
  const [question, setQuestion] = useState("");
  const [strategy, setStrategy] = useState("hybrid");
  const [useRerank, setUseRerank] = useState(true);
  const [result, setResult] = useState(null);
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);
  const [docText, setDocText] = useState("");
  const [stats, setStats] = useState(null);
  const [ingestMsg, setIngestMsg] = useState("");

  useEffect(() => {
    axios.get(`${API}/api/v1/rag/stats`).then(r => setStats(r.data)).catch(() => {});
  }, [ingestMsg]);

  const query = async () => {
    if (!question.trim()) return;
    setLoading(true); setResult(null);
    try {
      const r = await axios.post(`${API}/api/v1/rag/query`,
        { question, strategy, rerank: useRerank });
      setResult(r.data);
    } catch (e) {
      setResult({ error: e.response?.data?.detail || e.message });
    } finally { setLoading(false); }
  };

  const compare = async () => {
    if (!question.trim()) return;
    setLoading(true); setComparison(null);
    try {
      const r = await axios.post(`${API}/api/v1/rag/compare`, { question });
      setComparison(r.data);
    } catch (e) {
      setComparison({ error: e.message });
    } finally { setLoading(false); }
  };

  const addDoc = async () => {
    if (!docText.trim()) return;
    try {
      const r = await axios.post(`${API}/api/v1/rag/ingest`,
        { text: docText, source: "user-doc" });
      setIngestMsg(`Added ${r.data.chunks_added} chunks. Total: ${r.data.total_chunks}`);
      setDocText("");
    } catch (e) { setIngestMsg("Failed to add document."); }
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
          <Box sx={{ display: "flex", gap: 1 }}>
            <Chip label={`${stats.total_docs} docs`} size="small" />
            <Chip label={`${stats.total_chunks} chunks`} size="small" variant="outlined" />
          </Box>
        )}
      </Box>

      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 2 }}>
        <Tab label="Query" />
        <Tab label="Compare Strategies" />
        <Tab label="Add Documents" />
      </Tabs>

      {/* Query Tab */}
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
          <FormControlLabel control={<Switch checked={useRerank}
            onChange={e => setUseRerank(e.target.checked)} />}
            label="CrossEncoder Re-ranking" />

          {result && (
            <Paper sx={{ p: 2, mt: 2 }}>
              {result.error ? <Alert severity="error">{result.error}</Alert> : (
                <>
                  <Typography variant="body1" sx={{ mb: 1 }}>{result.answer}</Typography>
                  <Box sx={{ display: "flex", gap: 1, flexWrap: "wrap", mb: 1 }}>
                    <Chip label={`Strategy: ${result.strategy}`} size="small" color="primary" />
                    {result.reranked && <Chip label="Re-ranked" size="small" color="success" />}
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

      {/* Compare Tab */}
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

      {/* Add Documents Tab */}
      {tab === 2 && (
        <Box>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 1 }}>
            Add text documents to the knowledge base. The RAG pipeline will answer
            questions about these documents.
          </Typography>
          <TextField fullWidth multiline rows={6}
            label="Paste document text here"
            value={docText} onChange={e => setDocText(e.target.value)}
            sx={{ mb: 1 }} />
          <Button variant="contained" onClick={addDoc} disabled={!docText.trim()}>
            Add to Knowledge Base
          </Button>
          {ingestMsg && <Alert severity="success" sx={{ mt: 1 }}>{ingestMsg}</Alert>}
        </Box>
      )}
    </Container>
  );
}
