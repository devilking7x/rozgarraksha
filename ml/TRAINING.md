# Training RozgarRaksha's model

## Dataset

Kaggle — **"Real or Fake Job Posting"** (17,880 postings, labelled real/fake):
https://www.kaggle.com/datasets/shivamb/real-or-fake-fake-jobposting-prediction

Columns used: `title`, `description`, `fraudulent` (0 = real, 1 = fake).

## Download

```bash
pip install kaggle
# Download your kaggle.json API token from kaggle.com/settings
# and place it at ~/.kaggle/kaggle.json (chmod 600)
kaggle datasets download -d shivamb/real-or-fake-fake-jobposting-prediction
unzip real-or-fake-fake-jobposting-prediction.zip -d ml/data/
```

Expected file after unzip: `ml/data/fake_job_postings.csv`.

## Run training

```bash
cd ml
python3 -m venv .venv && source .venv/bin/activate
pip install -r ../backend/requirements.txt
python3 train.py
```

What it does:

1. Loads the CSV, builds `text = title + " [SEP] " + description`.
2. 80/20 stratified train/test split.
3. Fine-tunes `distilbert-base-uncased` (binary classification, 3 epochs,
   lr 2e-5, batch 16).
4. Prints test accuracy + F1, saves the model + tokenizer to `ml/model/`.

## Expected metrics

**None yet — no training run has been executed.** After the first run,
record the real test accuracy and F1 here and in the main README. Do not
quote any metric before then.

## Hardware notes

- Training on CPU works but is slow (17,880 short texts, 3 epochs — expect
  a few hours). A free Kaggle GPU notebook or Google Colab T4 is the
  practical route for the first run.
- `ml/model/` is gitignored (large artifacts) — the trained model is not
  committed to the repo.

## After training

Wire the model into the backend: replace the `MODEL_LOADED` stub in
`backend/main.py` with a real `transformers` pipeline load from `ml/model/`
and combine `model_probability` with the rule score (0.6 model / 0.4 rules).
