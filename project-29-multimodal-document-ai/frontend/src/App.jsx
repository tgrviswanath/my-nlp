import React, { useState } from "react";
import { Container, Typography, Button, TextField, Box, Paper, Chip } from "@mui/material";
import axios from "axios";

const API = process.env.REACT_APP_API_URL || "http://localhost:8000";

export default function App() {
  const [file, setFile] = useState(null);
  const [uploadResult, setUploadResult] = useState(null);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [loading, setLoading] = useState(false);

  const upload = async () => {
    if (!file) return;
    setLoading(true);
    const form = new FormData();
    form.append("file", file);
    try {
      const r = await axios.post(`${API}/api/v1/upload`, form);
      setUploadResult(r.data);
    } catch (e) {
      setUploadResult({ error: e.message });
    } finally { setLoading(false); }
  };

  const ask = async () => {
    setLoading(true);
    try {
      const r = await axios.post(`${API}/api/v1/ask`, { question });
      setAnswer(r.data);
    } catch (e) {
      setAnswer({ error: e.message });
    } finally { setLoading(false); }
  };

  return (
    <Container maxWidth="md" sx={{ mt: 4 }}>
      <Typography variant="h4" gutterBottom>Multimodal Document AI</Typography>
      <Box sx={{ mb: 3 }}>
        <input type="file" accept=".pdf,.png,.jpg,.jpeg,.tiff" onChange={e => setFile(e.target.files[0])} />
        <Button variant="contained" onClick={upload} disabled={loading || !file} sx={{ ml: 1 }}>
          Upload & Index
        </Button>
        {uploadResult && <Paper sx={{ p: 1, mt: 1 }}><pre style={{ fontSize: 12 }}>{JSON.stringify(uploadResult, null, 2)}</pre></Paper>}
      </Box>
      <Box sx={{ display: "flex", gap: 1, mb: 2 }}>
        <TextField fullWidth label="Ask about the document" value={question} onChange={e => setQuestion(e.target.value)} />
        <Button variant="contained" onClick={ask} disabled={loading || !question}>Ask</Button>
      </Box>
      {answer && (
        <Paper sx={{ p: 2 }}>
          {answer.error ? <Typography color="error">{answer.error}</Typography> : (
            <>
              <Typography variant="body1" sx={{ mb: 1 }}>{answer.answer}</Typography>
              {answer.sources?.map((s, i) => (
                <Chip key={i} label={`Page ${s.page} | ${s.type} | ${(s.score * 100).toFixed(0)}%`} size="small" sx={{ mr: 0.5 }} />
              ))}
            </>
          )}
        </Paper>
      )}
    </Container>
  );
}
