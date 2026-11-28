# Exercise: from a chain to a graph with an approval gate

## Problem statement

Larkspur Cloud's handbook assistant is an LCEL chain. It retrieves three passages, fills a prompt and returns the model's answer in one call. Billing now wants to read every reply about money before it reaches a customer, and a reply may wait hours for that review. A chain cannot stop halfway and pick up later, so you turn it into a LangGraph graph with a checkpoint and a human approval step.

Two rules apply. From lesson 7.4, a migration keeps the old behaviour, so the graph's drafts must match the chain's answers on a fixed question set before the chain is retired. From lesson 9.2, the gate approves only an exact value and treats anything else as no.

## What you will learn

- Rebuild an LCEL chain as graph nodes that each return only the keys they change.
- Check a migration by comparing the graph's drafts with the chain's answers as exact strings.
- Route a draft to a review node with a conditional edge, and pause it there with `interrupt()`.
- Read a parked thread's `next` and checkpoint count, and resume it from a second compiled graph.
- Count what a resumed node does twice, and move it out of the gate.

## Before you start

### Lessons

- [M07 LCEL, Runnables & Chains](../m07_lcel_runnables_and_chains/mandatory/theory/README.md): lesson 7.1 [LCEL and the Runnable interface](../m07_lcel_runnables_and_chains/mandatory/theory/01_lcel_and_the_runnable_interface/README.md) for `RunnableLambda` and `RunnablePassthrough`, lesson 7.2 [LCEL deep dive](../m07_lcel_runnables_and_chains/mandatory/theory/02_lcel_deep_dive/README.md) for the Larkspur RAG chain, and lesson 7.4 [Legacy chains and migration to LCEL](../m07_lcel_runnables_and_chains/mandatory/theory/04_legacy_chains_and_migration_to_lcel/README.md) for checking a migration on a fixed question set.
- [M08 LangGraph Core](../m08_langgraph_core/mandatory/theory/README.md): lesson 8.1 [State graphs and reducers](../m08_langgraph_core/mandatory/theory/01_state_graphs_and_reducers/README.md), lesson 8.2 [Conditional edges and LLM nodes](../m08_langgraph_core/mandatory/theory/02_conditional_edges_and_llm_nodes/README.md) and lesson 8.4 [Nodes, runtime context and Command](../m08_langgraph_core/mandatory/theory/04_nodes_runtime_context_and_command/README.md).
- [M09 LangGraph Runtime](../m09_langgraph_runtime/mandatory/theory/README.md): lesson 9.1 [Checkpointing and threads](../m09_langgraph_runtime/mandatory/theory/01_checkpointing_and_threads/README.md), lesson 9.2 [Interrupts and human-in-the-loop](../m09_langgraph_runtime/mandatory/theory/02_interrupts_and_human_in_the_loop/README.md) and lesson 9.6 [State management in practice](../m09_langgraph_runtime/mandatory/theory/06_state_management_in_practice/README.md) for the double-run gate.

### Dataset

The Larkspur Cloud handbook (13 files) and its golden set, in [data/](data/README.md). The exercise runs the first 10 questions that have evidence spans, `g01` to `g10`.

### Code

`load_handbook`, `load_jsonl` and `tfidf_retriever` from [src/lab_kit.py](../../src/lab_kit.py), the recursive splitter from `langchain_text_splitters`, `ChatOllama` from `langchain_ollama`, and `StateGraph`, `InMemorySaver`, `interrupt` and `Command` from `langgraph`.

### Environment

The course's default environment (`uv run jupyter lab`) and a local Ollama server with `qwen2.5:3b` pulled (`ollama pull qwen2.5:3b`). Everything runs offline, with no API keys. The reviewer is scripted: the notebook resumes each paused thread with `Command(resume=...)` and a fixed decision, where an app would pass a person's click.

## Experiment workflow

The questions, the retriever, the prompt, the model and its temperature stay fixed. Only the wrapper changes, from one chain call to a graph that can stop between calls.

```mermaid
flowchart TD
    load["Load the handbook and 10 golden questions"]
    load --> chain["Chain: retrieve, prompt, model, parser"]
    load --> graph["Graph: retrieve, then draft"]
    graph --> route{"Top passage from a billing file?"}
    route -->|no| send["send"]
    route -->|yes| review["review: interrupt(), thread parked"]
    review --> resume["Scripted reviewer: Command(resume=...)"]
    resume -->|"exactly approve"| send
    resume -->|"anything else"| hold["hold"]
    chain --> compare["Compare drafts with the chain's answers"]
    graph --> compare
    send --> count["Count checkpoints and review notices"]
    hold --> count
```

Extension: move the review notice into its own node and count it again.

## Implementation tasks

### 01 Load the data

Load the handbook and the golden set from `data/larkspur/`. Split the handbook with the recursive splitter at 500 characters with 50 of overlap, keep the file name of every chunk, and build a TF-IDF retriever with `k = 3`.

### 02 Build the chain

Build the M07 chain: a dict whose `context` branch retrieves and joins the passages, each tagged with its file name, and whose `question` branch passes the question through, then the prompt, the model and a string parser. Run it on the 10 questions and keep the answers.

```python
answer_step = ANSWER | ChatOllama(model="qwen2.5:3b", temperature=0) | StrOutputParser()
chain = {"context": RunnableLambda(context_of), "question": RunnablePassthrough()} | answer_step
```

### 03 Turn it into a graph

Give each step of the chain its own node. `retrieve` writes `context` and `sources`, and `draft` runs the same `answer_step` on them. A conditional edge after `draft` goes to `review` when the top passage comes from `01_billing.md`, `02_refunds.md` or `12_sla_credits.md`, and to `send` otherwise. `review` calls `interrupt()` with the question, the draft and the sources, then returns `Command(goto="send")` only for the exact value `"approve"` and `Command(goto="hold")` for anything else. Add one line above `interrupt()` that counts a review notice per thread. Compile with `InMemorySaver`.

### 04 Run every thread once

Invoke the graph once per question, with the question id as the `thread_id`. For each thread, record whether the result holds `__interrupt__`, the `next` of `get_state`, the number of checkpoints in `get_state_history`, and whether the draft equals the chain's answer as an exact string.

### 05 Resume as the reviewer

Compile a second graph, `worker_b`, from the same builder and the same saver. Resume the parked threads on it, in order, with these values, and record the status, the checkpoints and the review notices of each thread.

```python
DECISIONS = ["approve", "Approve", "yes", "no"]
worker_b.invoke(Command(resume=decision), {"configurable": {"thread_id": qid}})
```

### 06 Extension: send the notice once

Build the same graph with a `notify` node between `draft` and `review`, and remove the counter from the gate. Copy each reviewed thread's saved values into a fresh thread with `update_state(..., as_node="draft")`, continue it with `invoke(None, ...)`, resume it with the same decision and count the notices again.

*New here:* lesson 9.1 copies state into a new thread with `update_state` and explains `as_node`. Passing `as_node="draft"` makes the copied state continue from the edge after `draft`, so the model is not called again.

## Record results

| Measure | Value |
|---|---|
| Questions run | 10 |
| Drafts identical to the chain's answers | |
| Sent without review | |
| Paused at review | |
| Checkpoints per thread: sent without review, paused, after resume | |
| Sent after review, resumed with "approve" | |
| Held after review, resumed with "Approve", "yes" or "no" | |
| Review notices per reviewed reply, notice above `interrupt()` | |
| Review notices per reviewed reply, notice in its own node (extension) | |

A thread is paused when the first call returns `__interrupt__` and `next` is `("review",)`. A checkpoint count comes from `get_state_history` on that thread.

## Done when

- Your table has every row filled from one run of the 10 questions.
- You can say whether the graph's drafts match the chain's answers, and why they can at temperature 0.
- You can name a question the billing gate let through without review and explain why the router missed it.
- You can explain why each reviewed reply produced two notices, and show the change that makes it one.

## Common mistakes

### Resuming with the question again

`invoke({"question": ...})` on a parked thread starts a new run on it. Resume with `Command(resume=value)`.

### Compiling without a checkpointer

The first call still returns `__interrupt__`, and the resume raises `RuntimeError` because nothing was saved (lesson 9.2).

### Approving on anything that looks like yes

A gate that never reads the resume value approves "no" as well, the rubber-stamp gate of lesson 9.2. Compare with one exact value.

### Work above `interrupt()`

The gate runs again from its first line on resume, so a notice, a counter or a model call above `interrupt()` happens twice (lessons 9.2 and 9.6).

### A new thread id for the resume

A different `thread_id` opens an empty thread, and nothing raises an error (lesson 9.1).

## Interview angle

"When would you move an LCEL chain to LangGraph?"

When the work has to stop and continue later, for example to wait for a person, retry, or loop. Keep the chain's steps as nodes, check the new path against the old answers on a fixed set, then add a checkpointer and a thread id so a parked run survives the wait and any worker can resume it. Approve only on an exact value, and keep side effects out of the gate.

## Worked solution

The worked solution is [solution/p03_exercise_solution.ipynb](solution/p03_exercise_solution.ipynb) ([open in Colab](https://colab.research.google.com/github/Sourav692/rag-agents-engineering/blob/main/p03_llm_application_frameworks/exercise/solution/p03_exercise_solution.ipynb)). Locally, open it from `exercise/solution/` so `../data/` resolves, and run it top to bottom with the default environment and Ollama running. In Colab, clone the repository first, because the notebook reads the corpus and `src/lab_kit.py` from it, and install and start Ollama in the runtime. The human approval step is scripted: the notebook resumes each paused thread with `Command(resume=...)` and a fixed decision from a list.

Our run, 28 November 2026, qwen2.5:3b through Ollama 0.40.6 at temperature 0, LangGraph 1.2.18, langchain-core 1.7.0, langchain-ollama 1.1.0 and scikit-learn 1.9.1, offline.

| Measure | Value |
|---|---|
| Questions run | 10 |
| Drafts identical to the chain's answers | 10 of 10 |
| Sent without review | 6 (g02, g03, g04, g05, g07, g10) |
| Paused at review | 4 (g01, g06, g08, g09) |
| Checkpoints per thread: sent without review, paused, after resume | 5, 4, 6 |
| Sent after review, resumed with "approve" | 1 (g01) |
| Held after review, resumed with "Approve", "yes" or "no" | 3 (g06, g08, g09) |
| Review notices per reviewed reply, notice above `interrupt()` | 2 |
| Review notices per reviewed reply, notice in its own node (extension) | 1 |

All 10 drafts match the chain's answers word for word. The `draft` node runs the chain's own `answer_step` on the same prompt and passages, and the model is deterministic at temperature 0, so the migration changed the wrapper and nothing else.

The gate stopped the four replies whose top passage came from a billing file. Each parked thread held 4 checkpoints with `next` set to `("review",)`, and `worker_b`, a separate compile on the same saver, resumed all four. Only "approve" reached `send`. "Approve", "yes" and "no" all went to `hold`, the fail-closed rule from lesson 9.2.

The router has a blind spot. g02, "What happens if my server goes down?", went out without review, but half of its answer is the service-credit rule in `12_sla_credits.md`. None of its three passages came from that file, so the gate never saw it. A gate that routes on retrieval inherits retrieval's misses. g03 shows the other edge of the rule: `01_billing.md` was its second passage, so a rule on any passage would have sent it to review. The reviewer also has work to do. g01's approved draft gives the 5 to 10 business days and leaves out the annual-plan full refund.

Every reviewed reply produced two notices, because `review` ran once to pause and once more on resume. With the notice in its own `notify` node, each reply produced one.

Back to the part: [README.md](../README.md)
