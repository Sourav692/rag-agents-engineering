# Exercise data

The solution reads only these files, through `../data/`. Never edit them. A solution that changes files works on a copy in memory, as the fact-change step does.

| File | What it is | Source and licence |
|---|---|---|
| [larkspur/](larkspur/README.md) | The Larkspur Cloud handbook (13 files) and the 30-question golden set, copied unchanged from the repository's `data/larkspur/`. | Written for this course, repository licence. |
| [train.jsonl](train.jsonl) | 101 refund and billing question and answer pairs for the LoRA adapter, one JSON object per line: `question`, `answer`, `source`. A copy of the M45 lab's training set. | Written for this course from the handbook, repository licence. |

## train.jsonl

Each answer restates a sentence of the handbook file named in `source`:

| `source` | Rows |
|---|---|
| `01_billing.md` | 32 |
| `02_refunds.md` | 18 |
| `12_sla_credits.md` | 16 |
| `13_onboarding.md` (trial credit, payment method) | 8 |
| `03_plans.md` (annual billing, traffic allowances) | 7 |
| `07_account_deletion.md` (invoices, unpaid balance) | 5 |
| `10_support_tiers.md` (the Billing ticket category) | 3 |
| `none` | 12 |

The 12 `none` rows teach the model to decline: six billing questions the handbook does not answer and six off-topic requests, each answered with *The handbook does not say.*

No training question is copied from `larkspur/golden.jsonl`, and the solution asserts this before it trains. No training question asks for a plan price, so the unanswerable test question `g26` is not taught by example. The other one, `g29` (a non-profit discount), has a near neighbour: the refusal row *Is there a discount for students?*
