import React, { useState } from "react";
import { Container, Typography, TextField, Button, Box, Paper, Chip } from "@mui/material";
import axios from "axios";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

export default function App() {
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const ask = async () => {
    setLoading(true);
    try {
      const r = await axios.post(`${API}/api/v1/ask`, { question, session_id: "demo" });
      setResult(r.data);
    } catch (e) {
      setResult({ error: e.message });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Container maxWidth="md" sx={{ mt: 4 }}>
      <Typography variant="h4" gutterBottom>LLM Observability & Tracing</Typography>
      <Box sx={{ display: "flex", gap: 1, mb: 2 }}>
        <TextField fullWidth label="Ask a question" value={question}
          onChange={e => setQuestion(e.target.value)} />
        <Button variant="contained" onClick={ask} disabled={loading || !question}>
          {loading ? "..." : "Ask"}
        </Button>
      </Box>
      {result && (
        <Paper sx={{ p: 2 }}>
          {result.error ? <Typography color="error">{result.error}</Typography> : (
            <>
              <Typography variant="body1" sx={{ mb: 1 }}>{result.answer}</Typography>
              <Box sx={{ display: "flex", gap: 1 }}>
                <Chip label={`${result.latency_ms}ms`} size="small" />
                <Chip label={`trace: ${result.trace_id?.slice(0,8)}...`} size="small" />
              </Box>
            </>
          )}
        </Paper>
      )}
    </Container>
  );
}
