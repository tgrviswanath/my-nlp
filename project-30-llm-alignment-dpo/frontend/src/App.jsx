import React, { useState, useEffect } from "react";
import {
  Container, Typography, Button, TextField, Box, Paper, Chip, Grid,
  LinearProgress, IconButton, Tooltip, Alert, Divider
} from "@mui/material";
import ThumbUpAltOutlinedIcon from "@mui/icons-material/ThumbUpAltOutlined";
import ThumbDownAltOutlinedIcon from "@mui/icons-material/ThumbDownAltOutlined";
import axios from "axios";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

const MODELS = [
  ["Base (Ollama)", "base_ollama"],
  ["SFT Model", "sft_model"],
  ["DPO Model", "dpo_model"],
];

export default function App() {
  const [status, setStatus] = useState({ stage: "idle", progress: 0 });
  const [prompt, setPrompt] = useState("Explain quantum computing in simple terms.");
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(false);
  const [fbMsg, setFbMsg] = useState("");
  const [stats, setStats] = useState(null);
  const [pairs, setPairs] = useState([]);

  const refreshFeedback = async () => {
    try {
      const [s, p] = await Promise.all([
        axios.get(`${API}/api/v1/train/feedback/stats`),
        axios.get(`${API}/api/v1/train/feedback/pairs`),
      ]);
      setStats(s.data);
      setPairs(p.data.pairs || []);
    } catch (_) {}
  };

  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const r = await axios.get(`${API}/api/v1/train/status`);
        setStatus(r.data);
      } catch (_) {}
    }, 3000);
    refreshFeedback();
    return () => clearInterval(interval);
  }, []);

  const trainSFT = async () => { await axios.post(`${API}/api/v1/train/sft`); };
  const trainDPO = async () => { await axios.post(`${API}/api/v1/train/dpo`); };

  const compare = async () => {
    setLoading(true);
    setFbMsg("");
    try {
      const r = await axios.post(`${API}/api/v1/train/compare`, { prompt });
      setComparison(r.data);
    } catch (e) {
      setComparison({ error: e.message });
    } finally {
      setLoading(false);
    }
  };

  const rate = async (modelKey, rating) => {
    if (!comparison || !comparison[modelKey]) return;
    try {
      const r = await axios.post(`${API}/api/v1/train/feedback`, {
        prompt,
        model: modelKey,
        response: comparison[modelKey],
        rating,
      });
      if (r.data.pair_created) {
        setFbMsg(
          `Preference pair created: preferred ${r.data.pair_created.chosen_model} ` +
          `over ${r.data.pair_created.rejected_model}`
        );
      } else {
        setFbMsg(`Saved ${rating === "up" ? "👍" : "👎"} for ${modelKey}. ` +
          "Thumb the opposite on another model to form a DPO pair.");
      }
      refreshFeedback();
    } catch (e) {
      setFbMsg(e.response?.data?.detail || e.message);
    }
  };

  return (
    <Container maxWidth="lg" sx={{ mt: 4, mb: 6 }}>
      <Typography variant="h4" gutterBottom>LLM Alignment — DPO Fine-Tuning</Typography>

      <Paper sx={{ p: 2, mb: 3 }}>
        <Typography variant="h6">Training Pipeline</Typography>
        <Box sx={{ display: "flex", gap: 2, mt: 1, mb: 2, flexWrap: "wrap" }}>
          <Button variant="contained" onClick={trainSFT}>1. Start SFT</Button>
          <Button variant="contained" color="secondary" onClick={trainDPO}>2. Start DPO</Button>
          <Chip label={`Stage: ${status.stage}`} />
          <Chip label={`Progress: ${((status.progress || 0) * 100).toFixed(0)}%`} />
        </Box>
        <LinearProgress variant="determinate" value={(status.progress || 0) * 100} />
        {status.error && <Typography color="error" sx={{ mt: 1 }}>{status.error}</Typography>}
        <Typography variant="caption" color="text.secondary" display="block" sx={{ mt: 1 }}>
          DPO training merges HH-RLHF with any human preference pairs you collect below
          (<code>USE_FEEDBACK_FOR_DPO=true</code>).
        </Typography>
      </Paper>

      <Paper sx={{ p: 2, mb: 3 }}>
        <Typography variant="h6">Compare Models + Human Feedback</Typography>
        <Box sx={{ display: "flex", gap: 1, mt: 1 }}>
          <TextField fullWidth label="Prompt" value={prompt} onChange={(e) => setPrompt(e.target.value)} />
          <Button variant="contained" onClick={compare} disabled={loading}>Compare</Button>
        </Box>
        {fbMsg && <Alert severity="info" sx={{ mt: 1 }}>{fbMsg}</Alert>}
      </Paper>

      {comparison?.error && <Alert severity="error">{comparison.error}</Alert>}

      {comparison && !comparison.error && (
        <Grid container spacing={2} sx={{ mb: 3 }}>
          {MODELS.map(([label, key]) => (
            <Grid item xs={12} md={4} key={key}>
              <Paper sx={{ p: 2, height: "100%" }}>
                <Box sx={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <Typography variant="subtitle1" fontWeight="bold">{label}</Typography>
                  <Box>
                    <Tooltip title="Prefer this answer (chosen)">
                      <IconButton color="success" size="small" onClick={() => rate(key, "up")}>
                        <ThumbUpAltOutlinedIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                    <Tooltip title="Reject this answer">
                      <IconButton color="error" size="small" onClick={() => rate(key, "down")}>
                        <ThumbDownAltOutlinedIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                  </Box>
                </Box>
                <Typography variant="body2" sx={{ mt: 1, whiteSpace: "pre-wrap" }}>
                  {comparison[key]}
                </Typography>
              </Paper>
            </Grid>
          ))}
        </Grid>
      )}

      <Paper sx={{ p: 2 }}>
        <Typography variant="h6">Feedback → DPO pairs</Typography>
        {stats && (
          <Box sx={{ display: "flex", gap: 1, my: 1, flexWrap: "wrap" }}>
            <Chip label={`Feedback: ${stats.feedback_count}`} size="small" />
            <Chip label={`👍 ${stats.thumbs_up}`} size="small" color="success" />
            <Chip label={`👎 ${stats.thumbs_down}`} size="small" color="error" />
            <Chip label={`DPO pairs: ${stats.pairs_count}`} size="small" color="primary" />
          </Box>
        )}
        <Divider sx={{ my: 1 }} />
        {pairs.length === 0 ? (
          <Alert severity="info">
            No pairs yet. Compare models, then 👍 one answer and 👎 another for the same prompt.
          </Alert>
        ) : (
          pairs.slice(0, 5).map((p) => (
            <Paper key={p.id} variant="outlined" sx={{ p: 1.5, mb: 1 }}>
              <Typography variant="caption" fontWeight="bold">Prompt:</Typography>
              <Typography variant="body2" sx={{ mb: 0.5 }}>{p.prompt}</Typography>
              <Typography variant="caption" color="success.main">
                Chosen ({p.chosen_model}): {String(p.chosen).slice(0, 160)}…
              </Typography>
              <Typography variant="caption" color="error.main" display="block">
                Rejected ({p.rejected_model}): {String(p.rejected).slice(0, 160)}…
              </Typography>
            </Paper>
          ))
        )}
      </Paper>
    </Container>
  );
}
