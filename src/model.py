from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline


PRIORITIES = ("High", "Medium", "Low")


def load_dataset(csv_path: str | Path) -> tuple[list[str], list[str]]:
    """Load task text and labels from a CSV file."""
    tasks: list[str] = []
    labels: list[str] = []

    with Path(csv_path).open("r", encoding="utf-8", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        if reader.fieldnames != ["task", "priority"]:
            raise ValueError("CSV must have exactly these columns: task, priority")

        for row_number, row in enumerate(reader, start=2):
            task = row["task"].strip()
            priority = row["priority"].strip()
            if not task:
                raise ValueError(f"Missing task text on row {row_number}")
            if priority not in PRIORITIES:
                raise ValueError(
                    f"Unsupported priority {priority!r} on row {row_number}. "
                    f"Use one of: {', '.join(PRIORITIES)}"
                )
            tasks.append(task)
            labels.append(priority)

    if len(tasks) < 50:
        raise ValueError("Dataset is too small. Add more labeled tasks before training.")

    return tasks, labels


def build_pipeline() -> Pipeline:
    """Create a small text classifier suitable for short todo tasks."""
    return Pipeline(
        steps=[
            (
                "vectorizer",
                TfidfVectorizer(
                    lowercase=True,
                    ngram_range=(1, 2),
                    min_df=1,
                ),
            ),
            (
                "classifier",
                LogisticRegression(
                    C=10,
                    max_iter=1000,
                    class_weight="balanced",
                    random_state=42,
                ),
            ),
        ]
    )


def save_model(model: Pipeline, model_path: str | Path) -> None:
    path = Path(model_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, path)


def load_model(model_path: str | Path) -> Pipeline:
    return joblib.load(Path(model_path))


def predict_task(model: Pipeline, task: str) -> dict[str, Any]:
    cleaned_task = task.strip()
    if not cleaned_task:
        raise ValueError("Task must not be empty")

    priority = model.predict([cleaned_task])[0]
    probabilities = model.predict_proba([cleaned_task])[0]
    class_labels = list(model.classes_)
    confidence = float(probabilities[class_labels.index(priority)])

    return {
        "other": priority,
        "confidence": round(confidence, 4),
    }
