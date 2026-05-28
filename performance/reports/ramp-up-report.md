# Ramp-Up Test Report

Base URL: `http://localhost:5000`

## Overall Metrics

| Metric | Value |
| --- | ---: |
| Total requests | 4218 |
| Total iterations | 3813 |
| Average response time | 5.47 ms |
| p95 response time | 10.15 ms |
| HTTP failure rate | 0.00% |
| Check pass rate | 100.00% |

## Phase Metrics

| Phase | Avg response time | p95 response time | HTTP failure rate |
| --- | ---: | ---: | ---: |
| 1 user | 4.50 ms | 6.08 ms | 0.00% |
| 10 users | 5.09 ms | 7.95 ms | 0.00% |
| 50 users | 5.52 ms | 10.31 ms | 0.00% |

## Questions To Answer

- At what load level does p95 response time increase noticeably?
- Does the server start returning failed HTTP requests?
- Does prediction latency stay acceptable for the expected learner workload?

## Short Analysis

The API handled the ramp-up without failed HTTP requests. p95 latency increased from `6.08 ms` at 1 user to `10.31 ms` at 50 users, which is a noticeable relative increase but still very low in absolute terms.

The server did not start returning failed responses at any tested load level, and the overall p95 response time of `10.15 ms` stayed far below the configured `p(95)<1000` threshold.
