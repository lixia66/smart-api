# Spike Test Report

Base URL: `http://localhost:5000`

## Overall Metrics

| Metric | Value |
| --- | ---: |
| Total requests | 3630 |
| Total iterations | 3300 |
| Average response time | 9.70 ms |
| p95 response time | 25.85 ms |
| HTTP failure rate | 0.00% |
| Check pass rate | 100.00% |

## Phase Metrics

| Phase | Avg response time | p95 response time | HTTP failure rate |
| --- | ---: | ---: | ---: |
| 5 users baseline | 6.33 ms | 10.58 ms | 0.00% |
| 100 users spike | 10.03 ms | 26.81 ms | 0.00% |
| 5 users recovery | 6.42 ms | 10.45 ms | 0.00% |

## Questions To Answer

- Does the API keep returning successful responses during the 100-user spike?
- How much does p95 response time increase during the spike?
- After traffic returns to 5 users, do response time and failures recover?

## Short Analysis

The API kept returning successful responses during the 100-user spike. p95 latency increased from `10.58 ms` at baseline to `26.81 ms` during the spike, then recovered to `10.45 ms` after traffic returned to 5 users.

No HTTP failures were observed in any phase, and all configured K6 thresholds passed.
