# Self-Healing API Test Report

Generated at: `2026-05-28T12:03:07.169731+00:00`
Target: `http://localhost:5000`
Result: **PASSED**

## Field-Healing Strategy

- Primary field: `priority`
- Fallback fields: `level`, `urgency`, `rank`

If the primary field is missing, the test tries each fallback field in order.
When a fallback is found, the test logs a warning and continues.

## Prediction Checks

| Task | Priority | Confidence | Field used | Used fallback |
| --- | --- | ---: | --- | --- |
| Prepare quarterly report | High | 0.8210 | rank | yes |
| Resolve urgent production bug before deadline | High | 0.9820 | rank | yes |
| Read newsletter | Low | 0.9288 | rank | yes |

## Warnings

- Expected field 'priority' was missing; used fallback field 'rank'.
- Expected field 'priority' was missing; used fallback field 'rank'.
- Expected field 'priority' was missing; used fallback field 'rank'.

## Fallback Logs

- Prepare quarterly report: Primary field 'priority' is missing.
- Prepare quarterly report: Trying fallback field 'level'.
- Prepare quarterly report: Trying fallback field 'urgency'.
- Prepare quarterly report: Trying fallback field 'rank'.
- Prepare quarterly report: Using fallback field 'rank'.
- Resolve urgent production bug before deadline: Primary field 'priority' is missing.
- Resolve urgent production bug before deadline: Trying fallback field 'level'.
- Resolve urgent production bug before deadline: Trying fallback field 'urgency'.
- Resolve urgent production bug before deadline: Trying fallback field 'rank'.
- Resolve urgent production bug before deadline: Using fallback field 'rank'.
- Read newsletter: Primary field 'priority' is missing.
- Read newsletter: Trying fallback field 'level'.
- Read newsletter: Trying fallback field 'urgency'.
- Read newsletter: Trying fallback field 'rank'.
- Read newsletter: Using fallback field 'rank'.
