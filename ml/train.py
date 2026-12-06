"""RozgarRaksha ML training — fine-tune DistilBERT for fake-job detection.

Dataset: Kaggle "Real or Fake Job Posting" (17,880 postings, labelled
real/fake) — download into ml/data/ first (see TRAINING.md).
Expected file: ml/data/fake_job_postings.csv with columns including
`title`, `description`, `fraudulent` (0 = real, 1 = fake).

Run:  python3 train.py
Output: model + tokenizer saved to ml/model/

NOTE: no training run has been executed yet. The accuracy / F1 numbers
below do not exist until this script is actually run — do not quote any.
"""

import os
from pathlib import Path

import pandas as pd
import torch
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
    Trainer,
    TrainingArguments,
)

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "fake_job_postings.csv"
MODEL_OUT = BASE_DIR / "model"
BASE_MODEL = "distilbert-base-uncased"
MAX_LEN = 256


def load_dataset() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"Dataset not found at {DATA_PATH}. "
            "Download it first — see TRAINING.md."
        )
    df = pd.read_csv(DATA_PATH)
    df["text"] = (
        df["title"].fillna("") + " [SEP] " + df["description"].fillna("")
    )
    df["label"] = df["fraudulent"].astype(int)
    return df[["text", "label"]]


class JobDataset(torch.utils.data.Dataset):
    def __init__(self, texts, labels, tokenizer):
        self.encodings = tokenizer(
            list(texts), truncation=True, padding=True, max_length=MAX_LEN
        )
        self.labels = list(labels)

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {k: torch.tensor(v[idx]) for k, v in self.encodings.items()}
        item["labels"] = torch.tensor(self.labels[idx])
        return item


def compute_metrics(eval_pred):
    logits, labels = eval_pred
    preds = logits.argmax(axis=-1)
    return {
        "accuracy": accuracy_score(labels, preds),
        "f1": f1_score(labels, preds),
    }


def main():
    df = load_dataset()
    print(f"Loaded {len(df)} postings; fake share: {df['label'].mean():.3f}")

    train_df, test_df = train_test_split(
        df, test_size=0.2, random_state=42, stratify=df["label"]
    )
    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL)
    train_ds = JobDataset(train_df["text"], train_df["label"], tokenizer)
    test_ds = JobDataset(test_df["text"], test_df["label"], tokenizer)

    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL, num_labels=2
    )
    args = TrainingArguments(
        output_dir=str(BASE_DIR / "runs"),
        num_train_epochs=3,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=32,
        eval_strategy="epoch",
        save_strategy="epoch",
        logging_steps=50,
        learning_rate=2e-5,
        weight_decay=0.01,
    )
    trainer = Trainer(
        model=model, args=args, train_dataset=train_ds,
        eval_dataset=test_ds, compute_metrics=compute_metrics,
    )
    trainer.train()
    metrics = trainer.evaluate()
    print("Test metrics:", metrics)

    MODEL_OUT.mkdir(parents=True, exist_ok=True)
    trainer.save_model(str(MODEL_OUT))
    tokenizer.save_pretrained(str(MODEL_OUT))
    print(f"Model saved to {MODEL_OUT}")


if __name__ == "__main__":
    main()
