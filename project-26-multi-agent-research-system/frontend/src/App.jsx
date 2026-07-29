import React, { useState } from "react";
import {
  Container, Typography, TextField, Button, Box, Paper,
  CircularProgress, Chip, Alert, Divider, LinearProgress,
  Accordion, AccordionSummary, AccordionDetails, Grid
} from "@mui/material";
import axios from "axios";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

const AGENT_COLORS = {
  supervisor: "default", researcher: "primary", writer: "secondary",
  fact_checker: "warning", critic: "success",
};

const EXAMPLES = [
  "Artificial Intelligence trends in 2025",
  "Climate change solutions",
  "Python vs JavaScript for backend development",
  "Benefits of microservices architecture",
];

function AgentBadge({ agent }) {
  return <Chip label={agent} size="small" color={AGENT_COLORS[agent] || "default"} sx={{ mr: 0.5 }} />;
}

function ScoreBar({ label, value, max = 5 }) {
  const pct = Math.round((value / max) * 100);
  const color = pct >= 70 ? "success" : pct >= 50 ? "warning" : "error";
  return (
    <Box sx={{ mb: 0.5 }}>
      <Box sx={{ display: "flex", justifyContent: "space-between" }}>
        <Typography variant="caption">{label}</Typography>
        <Typography variant="caption" fontWeight="bold">{value}/{max}</Typography>
      </Box>
      <LinearProgress variant="determinate" value={pct} color={color} sx={{ height: 6, borderRadius: 3 }} />
    </Box>
  );
}

export default function App() {
  const [topic, setTopic] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [currentAgent, setCurrentAgent] = useState("");

  const AGENT_STEPS = ["researcher", "writer", "fact_checker", "critic"];

  const runResearch = async () => {
    if (!topic.trim() || loading) return;
    setLoading(true); setResult(null); setCurrentAgent("researcher");

    // Cycle through agent names while loading for visual feedback
    let stepIdx = 0;
    const timer = setInterval(() => {
      stepIdx = (stepIdx + 1) % AGENT_STEPS.length;
      setCurrentAgent(AGENT_STEPS[stepIdx]);
    }, 4000);

    try {
      const r = await axios.post(`${API}/api/v1/research/run`, { topic }, { timeout: 300000 });
      setResult(r.data);
    } catch (e) {
      setResult({ error: e.response?.data?.detail || e.message });
    } finally {
      clearInterval(timer);
      setLoading(false);
      setCurrentAgent("");
    }
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 3, mb: 6 }}>
      <Typography variant="h4" fontWeight="bold" gutterBottom>
        Multi-Agent Research System
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        4 specialized agents collaborate: Researcher → Writer → Fact Checker → Critic
      </Typography>

      {/* Agent pipeline visual */}
      <Box sx={{ display: "flex", gap: 1, alignItems: "center", mb: 2, flexWrap: "wrap" }}>
        {AGENT_STEPS.map((a, i) => (
          <React.Fragment key={a}>
            <Chip label={a.replace("_", " ")} color={AGENT_COLORS[a]}
              variant={currentAgent === a ? "filled" : "outlined"}
              sx={{ fontWeight: currentAgent === a ? "bold" : "normal" }} />
            {i < AGENT_STEPS.length - 1 && <Typography color="text.secondary">→</Typography>}
          </React.Fragment>
        ))}
      </Box>

      {/* Topic input */}
      <Box sx={{ display: "flex", flexWrap: "wrap", gap: 1, mb: 1 }}>
        {EXAMPLES.map(ex => (
          <Chip key={ex} label={ex} size="small" variant="outlined" clickable onClick={() => setTopic(ex)} />
        ))}
      </Box>
      <Box sx={{ display: "flex", gap: 1, mb: 3 }}>
        <TextField fullWidth label="Research topic" value={topic}
          onChange={e => setTopic(e.target.value)}
          onKeyDown={e => e.key === "Enter" && runResearch()} />
        <Button variant="contained" onClick={runResearch} disabled={loading || !topic.trim()} sx={{ minWidth: 140 }}>
          {loading ? (
            <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
              <CircularProgress size={16} color="inherit" />
              <span>{currentAgent || "thinking"}...</span>
            </Box>
          ) : "Research"}
        </Button>
      </Box>

      {result?.error && <Alert severity="error">{result.error}</Alert>}

      {result && !result.error && (
        <Grid container spacing={2}>
          {/* Report */}
          <Grid item xs={12} md={8}>
            <Paper sx={{ p: 2 }}>
              <Box sx={{ display: "flex", justifyContent: "space-between", mb: 1 }}>
                <Typography variant="h6">Research Report</Typography>
                <Chip label={result.task_id} size="small" variant="outlined" />
              </Box>
              <Typography variant="body2" sx={{ whiteSpace: "pre-wrap", lineHeight: 1.7 }}>
                {result.report}
              </Typography>
              {result.sources?.length > 0 && (
                <>
                  <Divider sx={{ my: 1.5 }} />
                  <Typography variant="caption" color="text.secondary">Sources</Typography>
                  {result.sources.map((s, i) => (
                    <Box key={i}>
                      <Typography variant="caption">
                        • {s.title}{s.url ? ` — ${s.url}` : ""}
                      </Typography>
                    </Box>
                  ))}
                </>
              )}
            </Paper>
          </Grid>

          {/* Quality panel */}
          <Grid item xs={12} md={4}>
            <Paper sx={{ p: 2, mb: 2 }}>
              <Box sx={{ display: "flex", alignItems: "center", gap: 1, mb: 1 }}>
                <AgentBadge agent="fact_checker" />
                <Typography variant="subtitle2">Fact Check</Typography>
              </Box>
              <Box sx={{ mb: 1 }}>
                <LinearProgress variant="determinate"
                  value={(result.fact_check?.confidence || 0) * 100}
                  color={result.fact_check?.confidence >= 0.8 ? "success" : "warning"}
                  sx={{ height: 10, borderRadius: 5 }} />
                <Typography variant="caption">
                  Confidence: {((result.fact_check?.confidence || 0) * 100).toFixed(0)}%
                  ({result.fact_check?.verified_claims?.length || 0} verified,{" "}
                  {result.fact_check?.issues?.length || 0} issues)
                </Typography>
              </Box>
              {result.fact_check?.issues?.length > 0 && (
                <Alert severity="warning" sx={{ py: 0 }}>
                  <Typography variant="caption">
                    {result.fact_check.issues[0]?.claim}
                  </Typography>
                </Alert>
              )}
            </Paper>

            <Paper sx={{ p: 2, mb: 2 }}>
              <Box sx={{ display: "flex", alignItems: "center", gap: 1, mb: 1 }}>
                <AgentBadge agent="critic" />
                <Typography variant="subtitle2">Quality Scores</Typography>
              </Box>
              <ScoreBar label="Completeness" value={result.critique?.completeness || 3} />
              <ScoreBar label="Accuracy" value={result.critique?.accuracy || 3} />
              <ScoreBar label="Clarity" value={result.critique?.clarity || 3} />
              {result.critique?.suggestions && (
                <Alert severity="info" sx={{ mt: 1, py: 0 }}>
                  <Typography variant="caption">{result.critique.suggestions}</Typography>
                </Alert>
              )}
            </Paper>

            {/* Agent event log */}
            <Accordion>
              <AccordionSummary>
                <Typography variant="caption">Agent Activity Log ({result.events?.length || 0} events)</Typography>
              </AccordionSummary>
              <AccordionDetails>
                {(result.events || []).map((e, i) => (
                  <Box key={i} sx={{ mb: 0.5 }}>
                    <AgentBadge agent={e.agent} />
                    <Typography variant="caption">{e.message}</Typography>
                  </Box>
                ))}
              </AccordionDetails>
            </Accordion>
          </Grid>
        </Grid>
      )}
    </Container>
  );
}
