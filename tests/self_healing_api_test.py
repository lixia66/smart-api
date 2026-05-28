from __future__ import annotations

import argparse
import json
import os
import sys
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable
from urllib import error, request


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DEFAULT_BASE_URL = "http://localhost:5000"
PRIMARY_PRIORITY_FIELD = "priority"
FALLBACK_PRIORITY_FIELDS = ("level", "urgency", "rank")
VALID_PRIORITIES = {"High", "Medium", "Low"}
DEFAULT_TASKS = (
    "Prepare quarterly report",
    "Resolve urgent production bug before deadline",
    "Read newsletter",
)


class ApiTestFailure(AssertionError):
    """Raised when the API cannot satisfy the test contract."""


@dataclass(frozen=True)
class JsonResponse:
    status_code: int
    body: dict[str, Any]


@dataclass(frozen=True)
class FieldResolution:
    expected_field: str
    actual_field: str
    value: Any
    used_fallback: bool


class HttpApiClient:
    def __init__(self, base_url: str, timeout_seconds: float) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def get_json(self, path: str) -> JsonResponse:
        return self._send("GET", path)

    def post_json(self, path: str, payload: dict[str, Any]) -> JsonResponse:
        return self._send("POST", path, payload)

    def _send(
        self, method: str, path: str, payload: dict[str, Any] | None = None
    ) -> JsonResponse:
        body = None
        headers = {"Accept": "application/json"}
        if payload is not None:
            body = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"

        api_request = request.Request(
            f"{self.base_url}{path}",
            data=body,
            headers=headers,
            method=method,
        )

        try:
            with request.urlopen(api_request, timeout=self.timeout_seconds) as response:
                return JsonResponse(
                    status_code=response.status,
                    body=_parse_json(response.read().decode("utf-8")),
                )
        except error.HTTPError as exc:
            return JsonResponse(
                status_code=exc.code,
                body=_parse_json(exc.read().decode("utf-8")),
            )
        except error.URLError as exc:
            raise ApiTestFailure(f"Could not connect to API: {exc.reason}") from exc


class FlaskApiClient:
    def __init__(self) -> None:
        from src.api import create_app

        self.client = create_app().test_client()

    def get_json(self, path: str) -> JsonResponse:
        response = self.client.get(path)
        return JsonResponse(response.status_code, response.get_json(silent=True) or {})

    def post_json(self, path: str, payload: dict[str, Any]) -> JsonResponse:
        response = self.client.post(path, json=payload)
        return JsonResponse(response.status_code, response.get_json(silent=True) or {})


def _parse_json(raw_body: str) -> dict[str, Any]:
    try:
        parsed = json.loads(raw_body or "{}")
    except json.JSONDecodeError as exc:
        raise ApiTestFailure(f"Response was not valid JSON: {raw_body!r}") from exc

    if not isinstance(parsed, dict):
        raise ApiTestFailure("Response JSON must be an object")

    return parsed


def log_api_return(
    method: str,
    path: str,
    response: JsonResponse,
    request_payload: dict[str, Any] | None = None,
) -> None:
    print(f"API RETURN: {method} {path} -> HTTP {response.status_code}")
    if request_payload is not None:
        print(f"API REQUEST BODY: {json.dumps(request_payload, sort_keys=True)}")
    print(f"API RESPONSE BODY: {json.dumps(response.body, sort_keys=True)}")


def resolve_priority_field(
    payload: dict[str, Any],
    log: Callable[[str], None] | None = None,
) -> FieldResolution:
    if PRIMARY_PRIORITY_FIELD in payload:
        if log is not None:
            log(
                f"Found primary field '{PRIMARY_PRIORITY_FIELD}'. "
                "No fallback needed."
            )
        return FieldResolution(
            expected_field=PRIMARY_PRIORITY_FIELD,
            actual_field=PRIMARY_PRIORITY_FIELD,
            value=payload[PRIMARY_PRIORITY_FIELD],
            used_fallback=False,
        )

    if log is not None:
        log(f"Primary field '{PRIMARY_PRIORITY_FIELD}' is missing.")

    for fallback_field in FALLBACK_PRIORITY_FIELDS:
        if log is not None:
            log(f"Trying fallback field '{fallback_field}'.")
        if fallback_field in payload:
            if log is not None:
                log(f"Using fallback field '{fallback_field}'.")
            return FieldResolution(
                expected_field=PRIMARY_PRIORITY_FIELD,
                actual_field=fallback_field,
                value=payload[fallback_field],
                used_fallback=True,
            )

    if log is not None:
        log("No priority-compatible fallback field was found.")

    tried_fields = ", ".join((PRIMARY_PRIORITY_FIELD, *FALLBACK_PRIORITY_FIELDS))
    available_fields = ", ".join(sorted(payload)) or "none"
    raise ApiTestFailure(
        "Prediction response is missing a priority-compatible field. "
        f"Tried: {tried_fields}. Available fields: {available_fields}."
    )


def validate_priority(value: Any) -> str:
    if value not in VALID_PRIORITIES:
        valid_values = ", ".join(sorted(VALID_PRIORITIES))
        raise ApiTestFailure(
            f"Priority value must be one of {valid_values}; received {value!r}."
        )

    return str(value)


def validate_confidence(payload: dict[str, Any]) -> float | None:
    if "confidence" not in payload:
        return None

    confidence = payload["confidence"]
    if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
        raise ApiTestFailure(
            f"Confidence must be a number between 0 and 1; received {confidence!r}."
        )

    return float(confidence)


def run_api_tests(client: Any, task_texts: tuple[str, ...], target: str) -> dict[str, Any]:
    warnings: list[str] = []
    fallback_logs: list[str] = []
    predictions: list[dict[str, Any]] = []

    health = client.get_json("/health")
    log_api_return("GET", "/health", health)
    if health.status_code != 200:
        raise ApiTestFailure(f"/health returned HTTP {health.status_code}: {health.body}")
    if health.body.get("status") != "ok":
        raise ApiTestFailure(f"/health did not return status=ok: {health.body}")

    for task_text in task_texts:
        request_payload = {"task": task_text}
        response = client.post_json("/predict", request_payload)
        log_api_return("POST", "/predict", response, request_payload)
        if response.status_code != 200:
            raise ApiTestFailure(
                f"/predict returned HTTP {response.status_code} for {task_text!r}: "
                f"{response.body}"
            )

        prediction_fallback_logs: list[str] = []
        resolution = resolve_priority_field(
            response.body,
            log=prediction_fallback_logs.append,
        )
        for fallback_log in prediction_fallback_logs:
            line = f"{task_text}: {fallback_log}"
            fallback_logs.append(line)
            print(f"FALLBACK LOG: {line}")

        priority = validate_priority(resolution.value)
        confidence = validate_confidence(response.body)

        warning = None
        if resolution.used_fallback:
            warning = (
                f"Expected field '{resolution.expected_field}' was missing; "
                f"used fallback field '{resolution.actual_field}'."
            )
            warnings.append(warning)
            print(f"WARNING: {warning}", file=sys.stderr)

        predictions.append(
            {
                "task": task_text,
                "priority": priority,
                "confidence": confidence,
                "field_used": resolution.actual_field,
                "used_fallback": resolution.used_fallback,
                "warning": warning,
                "fallback_logs": prediction_fallback_logs,
                "raw_response": response.body,
            }
        )

    return {
        "status": "passed",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "target": target,
        "primary_field": PRIMARY_PRIORITY_FIELD,
        "fallback_fields": list(FALLBACK_PRIORITY_FIELDS),
        "health": health.body,
        "warnings": warnings,
        "fallback_logs": fallback_logs,
        "predictions": predictions,
    }


def run_field_resolution_self_check() -> None:
    examples = [
        ({"priority": "High"}, "priority", False),
        ({"level": "High"}, "level", True),
        ({"urgency": "Medium"}, "urgency", True),
        ({"rank": "Low"}, "rank", True),
    ]

    for payload, expected_field, expected_fallback in examples:
        resolution = resolve_priority_field(payload)
        priority = validate_priority(resolution.value)
        if resolution.actual_field != expected_field:
            raise ApiTestFailure(
                f"Expected field {expected_field!r}, got {resolution.actual_field!r}"
            )
        if resolution.used_fallback is not expected_fallback:
            raise ApiTestFailure(f"Unexpected fallback state for payload {payload}")
        print(
            f"PASS: {payload} -> {resolution.actual_field}={priority} "
            f"(fallback={resolution.used_fallback})"
        )

    try:
        resolve_priority_field({"confidence": 0.8})
    except ApiTestFailure as exc:
        print(f"PASS: missing priority-compatible field fails properly: {exc}")
    else:
        raise ApiTestFailure("Missing priority-compatible field should fail")


def write_reports(report: dict[str, Any], report_dir: Path) -> tuple[Path, Path]:
    report_dir.mkdir(parents=True, exist_ok=True)
    json_path = report_dir / "self-healing-api-test-report.json"
    markdown_path = report_dir / "self-healing-api-test-report.md"

    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    markdown_path.write_text(render_markdown_report(report), encoding="utf-8")

    return json_path, markdown_path


def render_markdown_report(report: dict[str, Any]) -> str:
    warnings = report["warnings"] or ["None"]
    warning_lines = "\n".join(f"- {warning}" for warning in warnings)
    fallback_logs = report.get("fallback_logs") or ["None"]
    fallback_log_lines = "\n".join(f"- {fallback_log}" for fallback_log in fallback_logs)

    prediction_rows = []
    for prediction in report["predictions"]:
        confidence = prediction["confidence"]
        confidence_text = "n/a" if confidence is None else f"{confidence:.4f}"
        fallback_text = "yes" if prediction["used_fallback"] else "no"
        prediction_rows.append(
            "| {task} | {priority} | {confidence} | {field_used} | {fallback} |".format(
                task=prediction["task"],
                priority=prediction["priority"],
                confidence=confidence_text,
                field_used=prediction["field_used"],
                fallback=fallback_text,
            )
        )

    return "\n".join(
        [
            "# Self-Healing API Test Report",
            "",
            f"Generated at: `{report['generated_at']}`",
            f"Target: `{report['target']}`",
            f"Result: **{report['status'].upper()}**",
            "",
            "## Field-Healing Strategy",
            "",
            f"- Primary field: `{report['primary_field']}`",
            "- Fallback fields: "
            + ", ".join(f"`{field}`" for field in report["fallback_fields"]),
            "",
            "If the primary field is missing, the test tries each fallback field in order.",
            "When a fallback is found, the test logs a warning and continues.",
            "",
            "## Prediction Checks",
            "",
            "| Task | Priority | Confidence | Field used | Used fallback |",
            "| --- | --- | ---: | --- | --- |",
            *prediction_rows,
            "",
            "## Warnings",
            "",
            warning_lines,
            "",
            "## Fallback Logs",
            "",
            fallback_log_lines,
            "",
        ]
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run a self-healing API contract test for /predict."
    )
    parser.add_argument(
        "--transport",
        choices=("http", "flask"),
        default=os.getenv("TEST_TRANSPORT", "http"),
        help="Use http for a running API or flask for the local Flask test client.",
    )
    parser.add_argument(
        "--base-url",
        default=os.getenv("BASE_URL", DEFAULT_BASE_URL),
        help="Base URL used when --transport=http.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=5,
        help="HTTP timeout in seconds.",
    )
    parser.add_argument(
        "--task",
        action="append",
        dest="tasks",
        help="Task text to test. Can be provided multiple times.",
    )
    parser.add_argument(
        "--report-dir",
        type=Path,
        default=Path("test-reports"),
        help="Directory where JSON and Markdown reports are written.",
    )
    parser.add_argument(
        "--self-check",
        action="store_true",
        help="Run field-resolution examples without calling the API.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        if args.self_check:
            run_field_resolution_self_check()
            return 0

        tasks = tuple(args.tasks or DEFAULT_TASKS)
        if args.transport == "flask":
            client = FlaskApiClient()
            target = "local Flask test client"
        else:
            client = HttpApiClient(args.base_url, args.timeout)
            target = args.base_url.rstrip("/")

        report = run_api_tests(client, tasks, target)
        json_path, markdown_path = write_reports(report, args.report_dir)
        print("Self-healing API test passed.")
        print(f"JSON report: {json_path}")
        print(f"Markdown report: {markdown_path}")
        return 0
    except ApiTestFailure as exc:
        print(f"Self-healing API test failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
