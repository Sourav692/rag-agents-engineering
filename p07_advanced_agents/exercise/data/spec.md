# Spec: Larkspur SLA credit

Write a Python module `credit.py` with one function:

```python
def sla_credit(availability: float, server_charges: float) -> float:
    ...
```

It returns the service credit, in USD, that one region's month of server charges earns.

## Rules from the handbook

These come from `larkspur/handbook/12_sla_credits.md`:

1. At 99.95% availability or above, there is no credit.
2. Below 99.95%, the credit is 10% of that month's server charges.
3. Below 99.0%, the credit is 25% of that month's server charges.

## Decisions the handbook leaves open

- `availability` is a percentage from 0 to 100, and `server_charges` is 0 or more. A value outside those ranges raises `ValueError`.
- The result is rounded to cents with `round(value, 2)`.

## Worked examples

| availability | server_charges | credit |
|---|---|---|
| 99.99 | 1000.00 | 0.00 |
| 99.95 | 1000.00 | 0.00 |
| 99.94 | 1000.00 | 100.00 |
| 99.00 | 1000.00 | 100.00 |
| 98.99 | 1000.00 | 250.00 |
| 97.50 | 333.33 | 83.33 |

## Tests

Write `test_credit.py` for pytest. It covers every worked example and both `ValueError` cases.
