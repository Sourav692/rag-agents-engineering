# Exercise data

The solution reads only these files, through `../data/`. Never edit them. The solution writes its SQLite files to a temporary folder and deletes it at the end.

| File | What it is | Source and licence |
|---|---|---|
| [messages.jsonl](messages.jsonl) | Six messages from Dana, a Larkspur Cloud customer (`id`, `user_id`, `thread`, `text`, `states`). Five go in her first thread and state one fact each. The sixth, in a later thread, changes her plan. | Written for this course; fictional; repository licence. |
| [questions.jsonl](questions.jsonl) | Five questions about Dana's facts (`id`, `question`, `expected`, `fact`), asked in new threads. `expected` is the word a reply must contain to count as a recall. | Written for this course; fictional; repository licence. |

The facts are chosen so a model cannot guess them: a shop name, a region, an email address and a server name that appear nowhere else. The plan is the one exception, because Larkspur has only three plans.
