import React, { useState, useEffect } from "react";
import {
  Container, Typography, TextField, Button, Box, Paper,
  Tab, Tabs, Chip, Alert, CircularProgress, Grid,
  LinearProgress, Divider, Tooltip
} from "@mui/material";
import axios from "axios";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

const SCORE_COLOR = (s) => s >= 0.8 ? "success" : s >= 0.5 ? "warning" : "error";
const JUDGE_COLOR = (s) => s >= 4 ? "success" : s >= 3 ? "warning" : "error";

function ScoreBar({ label, value, max = 1 }) {
  if (value == null) return null;
  const pct = Math.round((value / max) * 100);
  return (
    <Box sx={{ mb: 1 }}>
      <Box sx={{ display: "flex", justifyContent: "space-between" }}>
        <Typography variant="caption">{label}</Typography>
        <Typography variant="caption" fontWeight="bold">{max === 5 ? `${value}/5` : value.toFixed(2)}</Typography>
      </Box>
      <LinearProgress variant="determinate" value={pct}
        color={max === 5 ? JUDGE_COLOR(value) : SCORE_COLOR(value)} sx={{ height: 8, borderRadius: 4 }} />
    </Box>
  );
}

const EXAMPLE = {
  question: "What is the capital of France?",
  answer: "The capital of France is Paris. It is also the largest city and a major cultural hub.",
  context: ["France is a country in Western Europe. Its capital and largest city is Paris.\nParis is known for the Eiffel Tower, the Louvre museum, and its cuisine."],
  ground_truth: "Paris is the capital of France.",
};

export default function App() {
  const [tab, setTab] = useState(0);
  const [form, setForm] = useState({ question: "", answer: "", context: "", ground_truth: "", run_label: "" });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [runs, setRuns] = useState([]);
  const [compareIds, setCompareIds] = useState({ a: "", b: "" });
  const [compareResult, setCompareResult] = useState(null);

  const loadRuns = () => {
    axios.get(`${API}/api/v1/eval/runs`).then(r => setRuns(r.data.runs || [])).catch(() => {});
  };

  useEffect(() => { loadRuns(); }, [result]);

  const update = (f) => (e) => setForm(prev => ({ ...prev, [f]: e.target.value }));
  const fillExample = () => setForm({ ...EXAMPLE, context: EXAMPLE.context.join("\n---\n"), run_label: "example" });

  const runEval = async () => {
    setLoading(true); setResult(null);
    try {
      const r = await axios.post(`${API}/api/v1/eval/run`, {
        ...form,
        context: form.context.split("\n---\n").map(s => s.trim()).filter(Boolean),
        save: true,
      });
      setResult(r.data);
    } catch (e) {
      setResult({ error: e.response?.data?.detail || e.message });
    } finally { setLoading(false); }
  };

  const runCompare = async () => {
    try {
      const r = await axios.post(`${API}/api/v1/eval/compare`,
        { run_id_a: compareIds.a, run_id_b: compareIds.b });
      setCompareResult(r.data);
    } catch (e) { setCompareResult({ error: e.message }); }
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 3, mb: 6 }}>
      <Typography variant="h4" fontWeight="bold" gutterBottom>LLM Evaluation Pipeline</Typography>
      <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 2 }}>
        <Tab label="Evaluate" />
        <Tab label="Runs & Regression" />
      </Tabs>

      {tab === 0 && (
        <Grid container spacing={2}>
          <Grid item xs={12} md={6}>
            <Paper sx={{ p: 2 }}>
              <Box sx={{ display: "flex", justifyContent: "space-between", mb: 1 }}>
                <Typography variant="h6">Input</Typography>
                <Button size="small" onClick={fillExample}>Load Example</Button>
              </Box>
              <TextField fullWidth label="Question" value={form.question} onChange={update("question")} sx={{ mb: 1 }} />
              <TextField fullWidth multiline rows={3} label="AI Answer" value={form.answer} onChange={update("answer")} sx={{ mb: 1 }} />
              <TextField fullWidth multiline rows={3}
                label="Context chunks (separate with ---)"
                value={form.context} onChange={update("context")} sx={{ mb: 1 }} />
              <TextField fullWidth label="Ground Truth (optional)" value={form.ground_truth} onChange={update("ground_truth")} sx={{ mb: 1 }} />
              <TextField fullWidth label="Run label (optional)" value={form.run_label} onChange={update("run_label")} sx={{ mb: 2 }} />
              <Button fullWidth variant="contained" onClick={runEval} disabled={loading || !form.question || !form.answer}>
                {loading ? <CircularProgress size={20} /> : "Run Full Evaluation"}
              </Button>
            </Paper>
          </Grid>

          <Grid item xs={12} md={6}>
            {result?.error && <Alert severity="error">{result.error}</Alert>}
            {result && !result.error && (
              <Paper sx={{ p: 2 }}>
                <Box sx={{ display: "flex", justifyContent: "space-between", mb: 1 }}>
                  <Typography variant="h6">Results</Typography>
                  {result.run_id && <Chip label={`Run: ${result.run_id}`} size="small" />}
                </Box>

                <Typography variant="subtitle2" gutterBottom>RAGAS Metrics</Typography>
                <ScoreBar label="Overall" value={result.scores?.ragas?.overall} />
                <ScoreBar label="Faithfulness" value={result.scores?.ragas?.faithfulness?.score} />
                <ScoreBar label="Answer Relevancy" value={result.scores?.ragas?.answer_relevancy?.score} />
                <ScoreBar label="Context Recall" value={result.scores?.ragas?.context_recall?.score} />
                <ScoreBar label="Context Precision" value={result.scores?.ragas?.context_precision?.score} />

                <Divider sx={{ my: 1.5 }} />
                <Typography variant="subtitle2" gutterBottom>LLM Judge (1-5)</Typography>
                <ScoreBar label="Correctness" value={result.scores?.llm_judge?.correctness} max={5} />
                <ScoreBar label="Completeness" value={result.scores?.llm_judge?.completeness} max={5} />
                <ScoreBar label="Clarity" value={result.scores?.llm_judge?.clarity} max={5} />
                {result.scores?.llm_judge?.feedback && (
                  <Alert severity="info" sx={{ mt: 1, py: 0 }}>
                    <Typography variant="caption">{result.scores.llm_judge.feedback}</Typography>
                  </Alert>
                )}

                <Divider sx={{ my: 1.5 }} />
                <Typography variant="subtitle2" gutterBottom>Hallucination Detection</Typography>
                <ScoreBar label="Non-hallucination score" value={result.scores?.hallucination?.score} />
                {result.scores?.hallucination?.unsupported_claims?.length > 0 && (
                  <Alert severity="warning" sx={{ mt: 1 }}>
                    <Typography variant="caption">
                      Unsupported claims: {result.scores.hallucination.unsupported_claims.join("; ")}
                    </Typography>
                  </Alert>
                )}
              </Paper>
            )}
          </Grid>
        </Grid>
      )}

      {tab === 1 && (
        <Box>
          <Typography variant="h6" gutterBottom>Evaluation Runs</Typography>
          {runs.length === 0 ? (
            <Alert severity="info">No runs yet. Run an evaluation first.</Alert>
          ) : (
            <Box sx={{ mb: 3 }}>
              {runs.map(r => (
                <Paper key={r.run_id} variant="outlined" sx={{ p: 1.5, mb: 1 }}>
                  <Box sx={{ display: "flex", gap: 1, alignItems: "center", flexWrap: "wrap" }}>
                    <Chip label={r.run_id} size="small" />
                    <Typography variant="caption" color="text.secondary">{r.timestamp}</Typography>
                    {r.metadata?.label && <Chip label={r.metadata.label} size="small" variant="outlined" />}
                    {Object.entries(r.scores).filter(([, v]) => typeof v === "number").map(([k, v]) => (
                      <Chip key={k} label={`${k.replace(/_/g, " ")}: ${typeof v === "number" && v <= 1 ? v.toFixed(2) : v}`}
                        size="small" color={SCORE_COLOR(v <= 5 && v > 1 ? v / 5 : v)} variant="outlined" />
                    ))}
                  </Box>
                </Paper>
              ))}
            </Box>
          )}

          <Divider sx={{ mb: 2 }}><Typography variant="caption">Compare Two Runs</Typography></Divider>
          <Box sx={{ display: "flex", gap: 1, mb: 1 }}>
            <TextField label="Run A ID" size="small" value={compareIds.a}
              onChange={e => setCompareIds(p => ({ ...p, a: e.target.value }))} />
            <TextField label="Run B ID" size="small" value={compareIds.b}
              onChange={e => setCompareIds(p => ({ ...p, b: e.target.value }))} />
            <Button variant="contained" onClick={runCompare}
              disabled={!compareIds.a || !compareIds.b}>Compare</Button>
          </Box>
          {compareResult?.deltas && (
            <Paper sx={{ p: 2 }}>
              <Box sx={{ display: "flex", gap: 1, mb: 1 }}>
                <Chip label={`Improved: ${compareResult.summary.improved}`} color="success" size="small" />
                <Chip label={`Regressed: ${compareResult.summary.regressed}`} color="error" size="small" />
                <Chip label={`Stable: ${compareResult.summary.stable}`} size="small" />
              </Box>
              {Object.entries(compareResult.deltas).map(([metric, d]) => (
                <Box key={metric} sx={{ display: "flex", gap: 2, alignItems: "center", mb: 0.5 }}>
                  <Typography variant="caption" sx={{ minWidth: 200 }}>{metric}</Typography>
                  <Typography variant="caption">{d.run_a?.toFixed ? d.run_a.toFixed(3) : d.run_a}</Typography>
                  <Typography variant="caption">→</Typography>
                  <Typography variant="caption">{d.run_b?.toFixed ? d.run_b.toFixed(3) : d.run_b}</Typography>
                  <Chip label={d.direction} size="small"
                    color={d.direction === "improved" ? "success" : d.direction === "regressed" ? "error" : "default"} />
                </Box>
              ))}
            </Paper>
          )}
        </Box>
      )}
    </Container>
  );
}
