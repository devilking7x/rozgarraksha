// RozgarRaksha extension popup (starter).
// Sends the current tab's visible job text to the backend /predict endpoint
// and shows the fraud score + verdict.

const API_URL = "http://127.0.0.1:8000";

document.getElementById("check").addEventListener("click", async () => {
  const resultEl = document.getElementById("result");
  resultEl.textContent = "Checking…";
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const [{ result: pageText }] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: () => document.body.innerText.slice(0, 12000),
    });
    const res = await fetch(`${API_URL}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: pageText, url: tab.url }),
    });
    if (!res.ok) throw new Error(`Backend returned ${res.status}`);
    const data = await res.json();
    const cls = data.verdict.toLowerCase();
    resultEl.innerHTML =
      `<p>Fraud score: <strong>${data.fraud_score}/100</strong> — ` +
      `<span class="${cls}"><strong>${data.verdict}</strong></span></p>` +
      (data.red_flags.length
        ? `<ul>${data.red_flags.map((f) => `<li>${f}</li>`).join("")}</ul>`
        : `<p>No red flags found.</p>`);
  } catch (e) {
    resultEl.textContent =
      "Could not reach the backend. Start it first: cd backend && uvicorn main:app --reload";
  }
});
