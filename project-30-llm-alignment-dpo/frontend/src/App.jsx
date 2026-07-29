import React, { useState, useEffect } from "react";
import { Container, Typography, Button, TextField, Box, Paper, Chip, Grid, LinearProgress } from "@mui/material";
import axios from "axios";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

export default function App() {
  const [status, setStatus] = useState({ stage: "idle", progress: 0 });
  const [prompt, setPrompt] = useState("Explain quantum computing in simple terms.");
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const interval = setInterval(async () => {
      try { const r = await axios.get(`${API}/api/v1/train/status`); setStatus(r.data); } catch (_) {}
    }, 3000);
    return () => clearInterval(interval);
  }, []);

  const trainSFT = async () => { await axios.post(`${API}/api/v1/train/sft`); };
  const trainDPO = async () => { await axios.post(`${API}/api/v1/train/dpo`); };

  const compare = async () => {
    setLoading(true);
    try {
      const r = await axios.post(`${API}/api/v1/train/compare`, { prompt });
      setComparison(r.data);
    } catch (e) {
      setComparison({ error: e.message });
    } finally { setLoading(false); }
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 4 }}>
      <Typography variant="h4" gutterBottom>LLM Alignment — DPO Fine-Tuning</Typography>

      <Paper sx={{ p: 2, mb: 3 }}>
        <Typography variant="h6">Training Pipeline</Typography>
        <Box sx={{ display: "flex", gap: 2, mt: 1, mb: 2 }}>
          <Button variant="contained" onClick={trainSFT}>1. Start SFT</Button>
          <Button variant="contained" color="secondary" onClick={trainDPO}>2. Start DPO</Button>
          <Chip label={`Stage: ${status.stage}`} />
          <Chip label={`Progress: ${(status.progress * 100).toFixed(0)}%`} />
        </Box>
        <LinearProgress variant="determinate" value={(status.progress || 0) * 100} />
        {status.error && <Typography color="error" sx={{ mt: 1 }}>{status.error}</Typography>}
      </Paper>

      <Paper sx={{ p: 2, mb: 3 }}>
        <Typography variant="h6">Compare Models</Typography>
        <Box sx={{ display: "flex", gap: 1, mt: 1 }}>
          <TextField fullWidth label="Prompt" value={prompt} onChange={e => setPrompt(e.target.value)} />
          <Button variant="contained" onClick={compare} disabled={loading}>Compare</Button>
        </Box>
      </Paper>

      {comparison && !comparison.error && (
        <Grid container spacing={2}>
          {[["Base (Ollama)", "base_ollama"], ["SFT Model", "sft_model"], ["DPO Model", "dpo_model"]].map(([label, key]) => (
            <Grid item xs={12} md={4} key={key}>
              <Paper sx={{ p: 2, height: "100%" }}>
                <Typography variant="subtitle1" fontWeight="bold">{label}</Typography>
                <Typography variant="body2" sx={{ mt: 1, whiteSpace: "pre-wrap" }}>{comparison[key]}</Typography>
              </Paper>
            </Grid>
          ))}
        </Grid>
      )}
    </Container>
  );
}
