import { check } from "k6";
import http from "k6/http";
import { Rate, Trend } from "k6/metrics";

export const BASE_URL = __ENV.BASE_URL || "http://localhost:5000";

const TASKS = [
  "Prepare quarterly report",
  "Resolve urgent production bug before deadline",
  "Read newsletter",
  "Book team lunch",
  "Patch security vulnerability",
  "Update API documentation",
  "Watch product tutorial",
  "Submit compliance audit documents",
];

export const apiFailures = new Rate("api_failures");
export const predictLatency = new Trend("predict_latency", true);

function taskForIteration() {
  return TASKS[(__VU + __ITER) % TASKS.length];
}

function readJson(response, path) {
  try {
    return response.json(path);
  } catch (error) {
    return undefined;
  }
}

export function hitHealth() {
  const response = http.get(`${BASE_URL}/health`, {
    tags: { endpoint: "health" },
  });

  const passed = check(response, {
    "health returns 200": (res) => res.status === 200,
    "health status is ok": (res) => readJson(res, "status") === "ok",
  });

  apiFailures.add(!passed);
  return response;
}

export function hitPredict() {
  const payload = JSON.stringify({ task: taskForIteration() });
  const response = http.post(`${BASE_URL}/predict`, payload, {
    headers: { "Content-Type": "application/json" },
    tags: { endpoint: "predict" },
  });

  predictLatency.add(response.timings.duration);

  const passed = check(response, {
    "predict returns 200": (res) => res.status === 200,
    "predict includes priority": (res) =>
      ["High", "Medium", "Low"].includes(readJson(res, "priority")),
    "predict includes confidence": (res) =>
      typeof readJson(res, "confidence") === "number",
  });

  apiFailures.add(!passed);
  return response;
}

function metricValue(data, name, stat) {
  const metric = data.metrics[name];
  if (!metric || !metric.values || metric.values[stat] === undefined) {
    return null;
  }
  return metric.values[stat];
}

function formatMs(value) {
  return value === null ? "n/a" : `${value.toFixed(2)} ms`;
}

function formatRate(value) {
  return value === null ? "n/a" : `${(value * 100).toFixed(2)}%`;
}

function formatCount(value) {
  return value === null ? "n/a" : String(Math.round(value));
}

function tableRow(label, durationMetric, failureMetric, data) {
  const avg = formatMs(metricValue(data, durationMetric, "avg"));
  const p95 = formatMs(metricValue(data, durationMetric, "p(95)"));
  const failed = formatRate(metricValue(data, failureMetric, "rate"));
  return `| ${label} | ${avg} | ${p95} | ${failed} |`;
}

export function renderSummary(data, config) {
  const lines = [
    `# ${config.title}`,
    "",
    `Base URL: \`${BASE_URL}\``,
    "",
    "## Overall Metrics",
    "",
    "| Metric | Value |",
    "| --- | ---: |",
    `| Total requests | ${formatCount(metricValue(data, "http_reqs", "count"))} |`,
    `| Total iterations | ${formatCount(metricValue(data, "iterations", "count"))} |`,
    `| Average response time | ${formatMs(metricValue(data, "http_req_duration", "avg"))} |`,
    `| p95 response time | ${formatMs(metricValue(data, "http_req_duration", "p(95)"))} |`,
    `| HTTP failure rate | ${formatRate(metricValue(data, "http_req_failed", "rate"))} |`,
    `| Check pass rate | ${formatRate(metricValue(data, "checks", "rate"))} |`,
    "",
    "## Phase Metrics",
    "",
    "| Phase | Avg response time | p95 response time | HTTP failure rate |",
    "| --- | ---: | ---: | ---: |",
  ];

  for (const phase of config.phases) {
    lines.push(
      tableRow(
        phase.label,
        `http_req_duration{${phase.tag}}`,
        `http_req_failed{${phase.tag}}`,
        data,
      ),
    );
  }

  lines.push(
    "",
    "## Questions To Answer",
    "",
    ...config.questions.map((question) => `- ${question}`),
    "",
    "## Short Analysis",
    "",
    "Replace this section after running the test. Compare p95 response time and failure rate across the phases above.",
    "",
  );

  return `${lines.join("\n")}\n`;
}
