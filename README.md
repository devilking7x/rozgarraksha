# RozgarRaksha — AI Fake Job Posting Detector

> Paste a job post link or text, get a fraud score (0–100), exact red flags, and a safe/unsafe verdict.

## The problem

Fake job listings are everywhere in India. Freshers are asked to pay a "registration fee",
a "training deposit", or a "security deposit" — and then the "HR" disappears. Fake recruiters
operate over WhatsApp and Telegram with free Gmail/Yahoo addresses, no verifiable company,
and salaries that are far too good to be true. Lakhs of job seekers lose money to these
scams every year.

RozgarRaksha helps a job seeker check a posting **before** applying or paying anything.

## What it does

1. **ML classifier** — a DistilBERT model fine-tuned on the public Kaggle
   "Real or Fake Job Posting" dataset (17,880 postings) classifies a posting as
   real or fake.
2. **Rule engine** — transparent, explainable checks that catch the classic scam
   patterns even when the model is unsure:
   - fee keywords (registration / training / security deposit / refundable fee)
   - HR contact on a free-email domain (Gmail / Yahoo / Hotmail)
   - WhatsApp / Telegram-only contact, no company email or website
   - salary far above the market range for the role
3. **Combined verdict** — model probability + rule hits → fraud score 0–100,
   a list of the exact red flags found, and a SAFE / CAUTION / UNSAFE verdict.
4. **Web app** — paste a job URL or the full post text and get the result.
5. **Chrome extension (v2)** — "Check this job" button on Naukri, Internshala and
   LinkedIn, with the score overlaid on the listing.

## Status (honest)

- ✅ Project scaffold: backend API skeleton, working rule engine, training script,
  starter frontend, extension starter.
- ❌ **No model has been trained yet.** The training script exists, but no training
  run has been executed and no accuracy / F1 numbers exist yet. Do not quote any
  metrics until `ml/train.py` has actually been run (see `ml/TRAINING.md`).
- ❌ Dataset has not been downloaded yet (see below).
- ❌ Frontend is a starter UI; it is not yet built or deployed.

## Stack

| Layer | Tech |
| --- | --- |
| ML | DistilBERT (`distilbert-base-uncased`), PyTorch, scikit-learn |
| Backend | FastAPI (Python), Pydantic |
| Frontend | Next.js (App Router), TypeScript, Tailwind CSS |
| Database | PostgreSQL (community blacklist + reported postings) |
| Extension | Chrome Manifest V3 |

## Dataset

**Kaggle — "Real or Fake Job Posting"** (17,880 job postings, labelled real/fake):
https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction

Download (needs a free Kaggle account + API token):

```bash
pip install kaggle
# place kaggle.json in ~/.kaggle/ (chmod 600)
kaggle datasets download -d shivamb/real-or-fake-fake-jobposting-prediction
unzip real-or-fake-fake-jobposting-prediction.zip -d ml/data/
```

The expected file is `fake_job_postings.csv`. See `ml/TRAINING.md` for the full
training flow.

## Setup

### Backend

```bash
cd backend
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
# API at http://127.0.0.1:8000 — docs at /docs
```

### ML training

```bash
cd ml
# after downloading the dataset into ml/data/
python3 train.py
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# UI at http://localhost:3000 — talks to the backend /predict endpoint
```

### Chrome extension

Load `extension/` as an unpacked extension in `chrome://extensions` (Developer mode).

## Project structure

```
rozgarraksha/
├── README.md
├── LICENSE
├── .gitignore
├── backend/
│   ├── main.py          # FastAPI app: /health, /predict
│   ├── rules.py         # rule engine (fee keywords, free-email HR, contact-only, salary)
│   └── requirements.txt
├── ml/
│   ├── train.py         # DistilBERT fine-tune on the Kaggle fake-job CSV
│   └── TRAINING.md      # dataset + training instructions
├── frontend/
│   ├── package.json
│   ├── app/page.tsx     # paste URL/text → score display
│   └── README.md
└── extension/
    ├── manifest.json    # Manifest V3
    ├── popup.html
    └── popup.js
```

## API

- `GET /health` → `{"status": "ok", "model_loaded": false}`
- `POST /predict` → body `{"text": "...", "url": "..."}` →

```json
{
  "fraud_score": 72,
  "verdict": "CAUTION",
  "red_flags": ["Fee keyword found: 'registration fee'", "HR contact uses Gmail"],
  "model_probability": null,
  "rules_triggered": 2
}
```

`model_probability` is `null` until a trained model is loaded from `ml/model/`.
Verdict bands: 0–29 SAFE, 30–69 CAUTION, 70–100 UNSAFE.

## Roadmap

- [ ] Download dataset + run first training, record real metrics
- [ ] Wire the trained model into `backend/main.py`
- [ ] PostgreSQL: community-reported fake postings + blacklist
- [ ] Company verification check (domain age, LinkedIn/MCA presence)
- [ ] Chrome extension v2: overlay on Naukri / Internshala / LinkedIn listings
- [ ] Hindi UI

## Ethics

This tool flags *risk signals* — it does not prove a posting is a scam, and a clean
score does not prove a posting is safe. Always verify the employer independently
before paying anything or sharing documents. Never pay a registration, training, or
security-deposit fee for a job.

## License

MIT — see `LICENSE`.

## Author

Mohd Raja ([devilking7x](https://github.com/devilking7x))
