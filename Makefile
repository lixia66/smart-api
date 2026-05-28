VENV ?= .venv
PYTHON ?= $(VENV)/bin/python
PIP ?= $(VENV)/bin/pip
K6 ?= k6
BASE_URL ?= http://localhost:5000

.PHONY: venv install train run health predict k6-ramp k6-spike k6-all self-healing-test self-healing-local self-healing-demo

venv:
	python3 -m venv $(VENV)

install: venv
	$(PIP) install -r requirements.txt

train:
	$(PYTHON) -m src.train

run:
	$(PYTHON) -m src.api

health:
	curl http://localhost:5000/health

predict:
	curl -X POST http://localhost:5000/predict \
		-H "Content-Type: application/json" \
		-d '{"task":"Prepare quarterly report"}'

k6-ramp:
	BASE_URL=$(BASE_URL) $(K6) run performance/k6/ramp-up.js

k6-spike:
	BASE_URL=$(BASE_URL) $(K6) run performance/k6/spike.js

k6-all: k6-ramp k6-spike

self-healing-test:
	BASE_URL=$(BASE_URL) $(PYTHON) tests/self_healing_api_test.py --transport http

self-healing-local:
	$(PYTHON) tests/self_healing_api_test.py --transport flask

self-healing-demo:
	$(PYTHON) tests/self_healing_api_test.py --self-check
