from __future__ import annotations

import argparse
import json
from pathlib import Path

from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

from .model import build_pipeline, load_dataset, save_model


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATASET = PROJECT_ROOT / "data" / "tasks.csv"
DEFAULT_MODEL = PROJECT_ROOT / "models" / "priority_model.joblib"
DEFAULT_METRICS = PROJECT_ROOT / "models" / "metrics.json"


def train(
    dataset_path: Path = DEFAULT_DATASET,
    model_path: Path = DEFAULT_MODEL,
    metrics_path: Path = DEFAULT_METRICS,
    min_accuracy: float = 0.70,
) -> dict[str, object]:
    tasks, labels = load_dataset(dataset_path)

    x_train, x_test, y_train, y_test = train_test_split(
        tasks,
        labels,
        test_size=0.25,
        random_state=42,
        stratify=labels,
    )

    model = build_pipeline()
    model.fit(x_train, y_train)

    predictions = model.predict(x_test)
    accuracy = accuracy_score(y_test, predictions)
    report = classification_report(y_test, predictions, output_dict=True)

    metrics: dict[str, object] = {
        "dataset": str(dataset_path),
        "model": str(model_path),
        "total_examples": len(tasks),
        "train_examples": len(x_train),
        "test_examples": len(x_test),
        "accuracy": round(float(accuracy), 4),
        "minimum_required_accuracy": min_accuracy,
        "classification_report": report,
    }

    if accuracy < min_accuracy:
        raise RuntimeError(
            f"Model accuracy {accuracy:.2%} is below required {min_accuracy:.0%}"
        )

    save_model(model, model_path)
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    return metrics


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train the smart todo priority model")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--model", type=Path, default=DEFAULT_MODEL)
    parser.add_argument("--metrics", type=Path, default=DEFAULT_METRICS)
    parser.add_argument("--min-accuracy", type=float, default=0.70)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    metrics = train(
        dataset_path=args.dataset,
        model_path=args.model,
        metrics_path=args.metrics,
        min_accuracy=args.min_accuracy,
    )
    print(json.dumps(metrics, indent=2))
    print(
        f"\nModel trained successfully with accuracy "
        f"{metrics['accuracy']:.2%}. Saved to {args.model}"
    )


if __name__ == "__main__":
    main()
