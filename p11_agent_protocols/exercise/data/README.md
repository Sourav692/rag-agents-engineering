# Lab data

The solution and its server read only these files, through `../data/`. Never edit them. A solution that changes files works on a copy in a temporary folder.

| File | What it is | Source and licence |
|---|---|---|
| [larkspur/](larkspur/README.md) | The Larkspur Cloud handbook (13 files) and the 30-question golden set, copied unchanged from the repository's `data/larkspur/`. | Written for this course; repository licence. |
| `agent_questions.jsonl` | The 10 golden questions the agent answers (`id`), each with `key_facts`: a list of facts, each a list of accepted spellings. An answer passes when it holds one spelling of every fact, after lower-casing. Taken from the golden set's reference answers. | Written for this exercise; repository licence. |
