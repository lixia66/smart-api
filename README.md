# Smart Todo APIs

Phase 1 builds a tiny machine-learning API that predicts whether a todo task is `High`, `Medium`, or `Low` priority.

## What Is Included

- `data/tasks.csv`: 200 manually labeled tasks.
- `src/train.py`: trains a scikit-learn classifier and checks accuracy is at least 70%.
- `src/api.py`: Flask API with `/health` and `/predict`.
- `models/`: generated model and metrics output after training.

## Setup

```bash
cd /Users/yan18/IdeaProjects/smart-todo-apis
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Train The Model

```bash
.venv/bin/python -m src.train
```

This reads `data/tasks.csv`, trains the model, prints evaluation metrics, and writes:

- `models/priority_model.joblib`
- `models/metrics.json`

The training script fails if accuracy is below `70%`.

## Run The API

```bash
.venv/bin/python -m src.api
```

The API starts on `http://localhost:5000`.

## Endpoints

Health:

```bash
curl http://localhost:5000/health
```

Response:

```json
{
  "status": "ok"
}
```

Predict:

```bash
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"task":"Prepare quarterly report"}'
```

Example response:

```json
{
  "priority": "High",
  "confidence": 0.82
}
```

## Make Commands

```bash
make install
make train
make run
make health
make predict
```

## Phase 2: K6 Performance Tests

The K6 scripts live in `performance/k6/` and write reports into `performance/reports/`.
K6 must be installed and available as `k6` on your PATH before running these commands.
On macOS with Homebrew, install it with:

```bash
brew install k6
```

Start the Flask API in one terminal:

```bash
.venv/bin/python -m src.api
```

Run the ramp-up test in another terminal:

```bash
make k6-ramp
```

Run the spike test:

```bash
make k6-spike
```

Use a different API URL if needed:

```bash
make k6-ramp BASE_URL=http://localhost:5000
```

Generated deliverables:

- `performance/reports/ramp-up-summary.json`
- `performance/reports/ramp-up-report.md`
- `performance/reports/spike-summary.json`
- `performance/reports/spike-report.md`
- `performance/reports/analysis.md`

## Phase 3: Self-Healing API Test

The self-healing test script lives in `tests/self_healing_api_test.py`.

It checks `/health` and `/predict`. For prediction responses, it expects `priority` first. If `priority` is missing, it tries these fallback fields in order:

- `level`
- `urgency`
- `rank`

If a fallback field is found, the test logs a warning and continues. If none of the fields are present, the test fails clearly.
During the run, the script prints each API response and the fallback decision trail.

Run against a running API:

```bash
.venv/bin/python -m src.api
make self-healing-test
```

Run locally with Flask's test client:

```bash
make self-healing-local
```

Run the field-resolution demo without calling the API:

```bash
make self-healing-demo
```

Generated reports:

- `test-reports/self-healing-api-test-report.json`
- `test-reports/self-healing-api-test-report.md`
