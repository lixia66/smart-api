# Performance Test Analysis

Test date: 2026-05-28
Base URL: `http://localhost:5000`
API under test: Flask priority prediction API

## Executive Summary

The API handled both the gradual ramp-up test and the sudden spike test successfully. No HTTP requests failed, all checks passed, and response times stayed far below the configured K6 thresholds.

The only noticeable latency increase happened during the 100-user spike, where p95 response time rose to `26.81 ms`. The API recovered afterward, returning to baseline performance with a recovery p95 of `10.45 ms`.

## Ramp-Up Test

Goal: gradually increase load from 1 user to 10 users to 50 users.

| Load level | Avg response time | p95 response time | HTTP failure rate |
| --- | ---: | ---: | ---: |
| 1 user | 4.50 ms | 6.08 ms | 0.00% |
| 10 users | 5.09 ms | 7.95 ms | 0.00% |
| 50 users | 5.52 ms | 10.31 ms | 0.00% |

Results:

- Response time increased gradually as users increased.
- p95 latency increased by about `30.76%` from 1 to 10 users.
- p95 latency increased by about `29.68%` from 10 to 50 users.
- The full increase from 1 to 50 users was about `69.57%`, but the absolute p95 latency was still only `10.31 ms`.
- The server did not start failing at any tested load level.

Conclusion:

The API stayed fast and stable up to 50 concurrent virtual users. There is no evidence of a performance bottleneck in this test range.

## Spike Test

Goal: simulate a sudden traffic burst from 5 users to 100 users, then return to 5 users.

| Phase | Avg response time | p95 response time | HTTP failure rate |
| --- | ---: | ---: | ---: |
| 5 users baseline | 6.33 ms | 10.58 ms | 0.00% |
| 100 users spike | 10.03 ms | 26.81 ms | 0.00% |
| 5 users recovery | 6.42 ms | 10.45 ms | 0.00% |

Results:

- The API did not crash during the 100-user spike.
- No HTTP requests failed during baseline, spike, or recovery.
- p95 latency increased by about `153.33%` during the spike, from `10.58 ms` to `26.81 ms`.
- After traffic returned to 5 users, p95 latency dropped by about `61.03%` from the spike phase.
- Recovery p95 latency was about `1.28%` lower than baseline, which indicates the service returned to normal performance after the burst.

Conclusion:

The API handled the sudden 100-user burst without failures and recovered quickly after the spike. The spike increased tail latency, but the absolute response time remained low.

## Final Conclusion

The API performed well under the tested conditions. Both tests passed their thresholds, failure rate stayed at `0.00%`, and check pass rate stayed at `100.00%`.

Recommended next steps:

- Test higher traffic levels, such as 250 or 500 virtual users, to find the real breaking point.
- Run longer tests, such as 10 to 30 minutes, to check for memory or resource issues.
- Test with a production WSGI server instead of Flask's development server before making production claims.
