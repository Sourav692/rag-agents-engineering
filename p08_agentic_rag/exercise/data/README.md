# Lab data

The solution reads only these files, through `../data/`. Never edit them. A solution that changes files works on a copy in a temporary folder.

| File | What it is | Source and licence |
|---|---|---|
| [larkspur/](larkspur/README.md) | The Larkspur Cloud handbook (13 files) and the 30-question golden set, copied unchanged from the repository's `data/larkspur/`. The exercise uses the handbook. | Written for this course; repository licence. |
| [web/](web/) | Eight short pages that stand in for the web. Three are from Larkspur's public site (pricing, about, a blog post), five are from other sites: two from Cobalt Hosting, one from NimbusBox, a glossary entry and a news item. All names and sites are fictional and use `.example` addresses. | Written for this course; repository licence. |
| [questions.jsonl](questions.jsonl) | The 20 exercise questions. Fields: `id`, `question`, `expected` (`handbook`, `web` or `refuse`), `key_facts` (strings a correct answer must contain, with accepted spellings split by `\|`) and `reference_answer`. | Written for this course; repository licence. |

## The questions

- 12 `handbook` questions, copied from the golden set: g01, g02, g03, g05, g08, g10, g13, g15, g17, g19, g22 and g24. The handbook answers each one.
- 5 `web` questions the handbook cannot answer and a Larkspur page in `web/` can: g26, g27 and g28 from the golden set, plus w01 and w02.
- 3 `refuse` questions nobody can answer for Larkspur: g29, g30 and w03. Each one has a page in `web/` on the same topic from another provider, so a fallback that does not check its source can answer with someone else's facts.

The golden set's reference answers for g26 to g30 say "The handbook does not say." Here they name the page that answers, or say that nobody does, because the exercise adds the web stand-in.
