"use client";

import { useState } from "react";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://127.0.0.1:8000";

type Verdict = "SAFE" | "CAUTION" | "UNSAFE";

type PredictResult = {
  fraud_score: number;
  verdict: Verdict;
  red_flags: string[];
  model_probability: number | null;
  rules_triggered: number;
};

const VERDICT_COLOR: Record<Verdict, string> = {
  SAFE: "#16a34a",
  CAUTION: "#d97706",
  UNSAFE: "#dc2626",
};

export default function Home() {
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [result, setResult] = useState<PredictResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function checkJob() {
    if (!text.trim() && !url.trim()) {
      setError("Paste the job posting text or a URL first.");
      return;
    }
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const res = await fetch(`${API_URL}/predict`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, url }),
      });
      if (!res.ok) throw new Error(`Backend returned ${res.status}`);
      setResult(await res.json());
    } catch (e) {
      setError(
        "Could not reach the backend. Start it first: cd backend && uvicorn main:app --reload",
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ maxWidth: 720, margin: "0 auto", padding: 24, fontFamily: "system-ui" }}>
      <h1>RozgarRaksha</h1>
      <p>Paste a job posting and check it before you apply — or pay anything.</p>

      <label>
        Job posting URL (optional)
        <input
          value={url}
          onChange={(e) => setUrl(e.target.value)}
          placeholder="https://…"
          style={{ display: "block", width: "100%", margin: "8px 0", padding: 10 }}
        />
      </label>

      <label>
        Job posting text
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Paste the full job description here…"
          rows={10}
          style={{ display: "block", width: "100%", margin: "8px 0", padding: 10 }}
        />
      </label>

      <button onClick={checkJob} disabled={loading} style={{ padding: "10px 20px" }}>
        {loading ? "Checking…" : "Check this job"}
      </button>

      {error && <p style={{ color: "#dc2626" }}>{error}</p>}

      {result && (
        <section style={{ marginTop: 24, border: "1px solid #ddd", padding: 16 }}>
          <h2>
            Fraud score: {result.fraud_score}/100 —{" "}
            <span style={{ color: VERDICT_COLOR[result.verdict] }}>{result.verdict}</span>
          </h2>
          {result.model_probability === null && (
            <p style={{ fontSize: 14 }}>
              Model not trained yet — score is from the rule engine only.
            </p>
          )}
          <h3>Red flags ({result.rules_triggered})</h3>
          {result.red_flags.length === 0 ? (
            <p>No red flags found — but always verify the employer independently.</p>
          ) : (
            <ul>
              {result.red_flags.map((flag) => (
                <li key={flag}>{flag}</li>
              ))}
            </ul>
          )}
        </section>
      )}
    </main>
  );
}
