# RozgarRaksha frontend (starter UI)

Next.js App Router starter. Paste a job posting URL or text, hit **Check this job**,
and the UI calls the FastAPI backend's `POST /predict` endpoint and shows the
fraud score, verdict, and red flags.

## Run

```bash
npm install
npm run dev
# http://localhost:3000
```

Backend must be running first (`cd ../backend && uvicorn main:app --reload`).
Set `NEXT_PUBLIC_API_URL` to point at the backend if it is not on
`http://127.0.0.1:8000`.

## Status

Starter UI only — not yet built, styled, or deployed. Tailwind setup and a
Hindi UI are on the roadmap.
