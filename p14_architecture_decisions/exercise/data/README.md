# Lab data

The solution reads only these files, through `../data/`. Never edit them; a solution that changes files works on a copy in a temporary folder.

| File | What it is | Source and licence |
|---|---|---|
| [larkspur/](larkspur/README.md) | The Larkspur Cloud handbook (13 files) and the 30-question golden set, copied unchanged from the repository's `data/larkspur/`. | Written for this course; repository licence. |
| [answer_checks.jsonl](answer_checks.jsonl) | The 20 questions the exercise runs, by golden-set id, each with the facts a correct answer must mention. | Written for this exercise from the golden set's reference answers; repository licence. |

## answer_checks.jsonl

One line per question: `id` (a golden-set id) and `facts`, a list of facts. Each fact is a list of accepted phrasings, and an answer mentions the fact when it contains any one of them after lower-casing and collapsing whitespace. An answer is correct when it mentions every fact.

The 20 questions are 15 the handbook answers (9 `lookup`, 4 `multi_hop`, 2 `numeric`) and the 5 `out_of_corpus` questions, g26 to g30. An out-of-corpus line has an empty `facts` list: the only correct reply is the refusal.

The facts are the smallest part of each reference answer that a customer needs, such as "5 to 10 business days" for g01 or the status page and service credits for g02. They check content, not wording, so a paraphrase outside the accepted phrasings is marked wrong. Read the answers behind every "wrong" before you trust the count.
