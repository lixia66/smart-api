# Smart Todo API Performance Test Report

Test date: 2026-05-28
Base URL: `http://localhost:5000`
Tool: K6
System under test: Flask API with `/health` and `/predict`
Source results:

- `performance/reports/ramp-up-summary.json`
- `performance/reports/spike-summary.json`

## Summary

The Smart Todo API passed the latest ramp-up and spike performance tests. The service handled gradual traffic growth up to 50 virtual users and a sudden spike to 100 virtual users without failed HTTP responses.

Overall result: **Pass**

## Test 1: Ramp-Up Test

Purpose: identify whether response time increases as concurrent users rise from 1 to 10 to 50.

| Load level | Avg response time | p95 response time | HTTP failure rate |
| --- | ---: | ---: | ---: |
| 1 user | 4.50 ms | 6.08 ms | 0.00% |
| 10 users | 5.09 ms | 7.95 ms | 0.00% |
| 50 users | 5.52 ms | 10.31 ms | 0.00% |

Findings:

- Response time increased as load increased, but the increase was small in absolute terms.
- p95 latency increased by about `30.76%` from 1 to 10 users and by about `29.68%` from 10 to 50 users.
- The largest phase p95 value was `10.31 ms` at 50 users.
- The overall ramp-up p95 value was `10.15 ms`, far below the configured `p(95)<1000` threshold.
- No server failures were observed.
- All K6 checks passed.

Answer:

Response time increased most meaningfully by 50 users, but the API remained fast and stable. The server did not start failing.

## Test 2: Spike Test

Purpose: simulate a sudden traffic burst from 5 users to 100 users and check whether the API recovers afterward.

| Phase | Avg response time | p95 response time | HTTP failure rate |
| --- | ---: | ---: | ---: |
| 5 users baseline | 6.33 ms | 10.58 ms | 0.00% |
| 100 users spike | 10.03 ms | 26.81 ms | 0.00% |
| 5 users recovery | 6.42 ms | 10.45 ms | 0.00% |

Findings:

- The API stayed available during the 100-user spike.
- p95 latency increased by about `153.33%`, from `10.58 ms` to `26.81 ms`, during the spike.
- After the spike, p95 latency recovered to `10.45 ms`, essentially back to the baseline result.
- No HTTP failures were observed in any phase.
- All K6 thresholds passed.

Answer:

The server did not crash during the spike and recovered afterward. The spike increased tail latency, but the absolute response time remained low for this workload.

## Overall Metrics

| Test | Total requests | Total iterations | Avg response time | p95 response time | HTTP failure rate | Check pass rate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Ramp-up | 4,218 | 3,813 | 5.47 ms | 10.15 ms | 0.00% | 100.00% |
| Spike | 3,630 | 3,300 | 9.70 ms | 25.85 ms | 0.00% | 100.00% |

## Conclusion

The API performed well in the latest test run. There were no failed requests, no crashes, all checks passed, and the measured p95 response times stayed far below the configured thresholds. The current API is suitable for the tested load levels.

For stronger confidence, future testing should use higher traffic levels, longer durations, and a production WSGI server rather than Flask's development server.
