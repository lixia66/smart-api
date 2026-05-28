import { sleep } from "k6";
import { hitHealth, hitPredict, renderSummary } from "./helpers.js";

export const options = {
  scenarios: {
    one_user: {
      executor: "ramping-vus",
      startVUs: 0,
      stages: [
        { duration: "10s", target: 1 },
        { duration: "20s", target: 1 },
      ],
      gracefulStop: "5s",
      tags: { load_level: "1" },
    },
    ten_users: {
      executor: "ramping-vus",
      startTime: "30s",
      startVUs: 1,
      stages: [
        { duration: "20s", target: 10 },
        { duration: "30s", target: 10 },
      ],
      gracefulStop: "5s",
      tags: { load_level: "10" },
    },
    fifty_users: {
      executor: "ramping-vus",
      startTime: "1m20s",
      startVUs: 10,
      stages: [
        { duration: "30s", target: 50 },
        { duration: "45s", target: 50 },
        { duration: "10s", target: 0 },
      ],
      gracefulStop: "5s",
      tags: { load_level: "50" },
    },
  },
  thresholds: {
    checks: ["rate>0.99"],
    http_req_failed: ["rate<0.05"],
    http_req_duration: ["p(95)<1000"],
    "http_req_duration{load_level:1}": ["p(95)<500"],
    "http_req_duration{load_level:10}": ["p(95)<750"],
    "http_req_duration{load_level:50}": ["p(95)<1500"],
    "http_req_failed{load_level:1}": ["rate<0.01"],
    "http_req_failed{load_level:10}": ["rate<0.02"],
    "http_req_failed{load_level:50}": ["rate<0.05"],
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
    title: "Ramp-Up Test Report",
    phases: [
      { label: "1 user", tag: "load_level:1" },
      { label: "10 users", tag: "load_level:10" },
      { label: "50 users", tag: "load_level:50" },
    ],
    questions: [
      "At what load level does p95 response time increase noticeably?",
      "Does the server start returning failed HTTP requests?",
      "Does prediction latency stay acceptable for the expected learner workload?",
    ],
  });

  return {
    "performance/reports/ramp-up-summary.json": JSON.stringify(data, null, 2),
    "performance/reports/ramp-up-report.md": markdown,
    stdout: markdown,
  };
}
