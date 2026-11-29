# Exercise data

The solution reads only these files, through `../data/`. Never edit them.

| File | What it is | Source and licence |
|---|---|---|
| `tickets.jsonl` | 20 support tickets with `id`, `ticket`, `category` and `language`: 7 Billing, 7 Technical and 6 Security, 12 in English and 8 in Spanish, Portuguese, German and French. | Written for this exercise from the Larkspur handbook; repository licence. |
| `examples.jsonl` | 3 example tickets for the few-shot prompt, one per category, one of them in Italian. None of them appears in `tickets.jsonl`. | Written for this exercise; repository licence. |
| [larkspur/](larkspur/README.md) | The Larkspur Cloud handbook (13 files) and its golden set, copied unchanged from the repository's `data/larkspur/`. The solution reads only the routing rule in `handbook/10_support_tiers.md`. | Written for this course; repository licence. |

## How the tickets were labelled

Each ticket was labelled by hand against the handbook's routing rule: "Billing for invoices, refunds and credits; Technical for servers, storage and the API; Security for access and suspected incidents". Several sit near a boundary on purpose:

- `t04` is about an outage but asks for service credits, which the handbook claims through a Billing ticket.
- `t07` is about suspended servers, but they were suspended for a failed payment, so it is Billing.
- `t10` asks for a higher API limit, which the handbook asks for through a Technical ticket.
- `t12` is about a disk problem, but it asks how to grant staff access to a server, so it is Security.
- `t03` names an API key, but the key has leaked, so it is a suspected incident and Security.

The `language` field is the English name of the language the ticket is written in.
