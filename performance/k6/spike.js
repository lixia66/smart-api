import { sleep } from "k6";
import { hitHealth, hitPredict, renderSummary } from "./helpers.js";

export const options = {
  scenarios: {
    baseline: {
      executor: "constant-vus",
      vus: 5,
      duration: "30s",
      gracefulStop: "1s",
      tags: { phase: "baseline" },
    },
    spike: {
      executor: "constant-vus",
      vus: 100,
      duration: "30s",
      startTime: "30s",
      gracefulStop: "1s",
      tags: { phase: "spike" },
    },
    recovery: {
      executor: "constant-vus",
      vus: 5,
      duration: "30s",
      startTime: "1m",
      gracefulStop: "5s",
      tags: { phase: "recovery" },
    },
  },
  thresholds: {
    checks: ["rate>0.98"],
    http_req_failed: ["rate<0.10"],
    http_req_duration: ["p(95)<2000"],
    "http_req_duration{phase:baseline}": ["p(95)<750"],
    "http_req_duration{phase:spike}": ["p(95)<3000"],
    "http_req_duration{phase:recovery}": ["p(95)<1000"],
    "http_req_failed{phase:baseline}": ["rate<0.02"],
    "http_req_failed{phase:spike}": ["rate<0.10"],
    "http_req_failed{phase:recovery}": ["rate<0.02"],
  },
};

export default function () {
  if (__ITER % 10 === 0) {
    hitHealth();
  }

  hitPredict();
  sleep(1);
}

export function handleSummary(data) {
  const markdown = renderSummary(data, {
    title: "Spike Test Report",
    phases: [
      { label: "5 users baseline", tag: "phase:baseline" },
      { label: "100 users spike", tag: "phase:spike" },
      { label: "5 users recovery", tag: "phase:recovery" },
    ],
    questions: [
      "Does the API keep returning successful responses during the 100-user spike?",
      "How much does p95 response time increase during the spike?",
      "After traffic returns to 5 users, do response time and failures recover?",
    ],
  });

  return {
    "performance/reports/spike-summary.json": JSON.stringify(data, null, 2),
    "performance/reports/spike-report.md": markdown,
    stdout: markdown,
  };
}
