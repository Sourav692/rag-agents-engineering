# Exercise: one task as a workflow and as a ReAct agent

## Problem statement

Larkspur Cloud's support team wants an assistant that answers customer questions from the handbook. One engineer wants a fixed workflow: retrieve four passages, answer once. Another wants a ReAct agent that searches as often as it needs. You build both on the same model, retriever and refusal rule, run them on the same 20 golden questions, and compare what each one costs and where each one fails.

The rule you apply comes from lesson 24.1: use a workflow when you can draw the task's steps before it runs, and pay for an agent only where its steps depend on what it finds. The agent has to earn its extra calls with answers the workflow gets wrong.

## What you will learn

- Build the same task as a fixed chain and as a `create_agent` ReAct agent, with everything else held fixed.
- Count model calls and tokens per question from each reply's `usage_metadata`.
- Cap an agent with `ModelCallLimitMiddleware` and read what a capped run returns.
- Score evidence recall over every search, and correctness against key facts from the reference answers.
- Label each failed run by kind and decide which design the task deserves.

## Before you start

### Lessons

- [M22 The Agent Loop & Tool Calling](../m22_agent_loop_and_tools/mandatory/theory/README.md): lesson 22.3 [Defining tools and binding them to a model](../m22_agent_loop_and_tools/mandatory/theory/03_defining_tools_and_binding_them_to_a_model/README.md) for the `@tool` schema, and lesson 22.5 [Tool errors and evaluating tool calls](../m22_agent_loop_and_tools/mandatory/theory/05_tool_errors_and_evaluating_tool_calls/README.md) for scoring a trace, checking synthesis against a reference answer and counting runs that never finish.
- [M23 ReAct Agents & LangChain create_agent](../m23_react_agents/mandatory/theory/README.md): lesson 23.1 [The ReAct loop in LangGraph](../m23_react_agents/mandatory/theory/01_the_react_loop_in_langgraph_tool_calling_vs_react/README.md) for what each round costs, and lesson 23.2 [ReAct with LangChain create_agent](../m23_react_agents/mandatory/theory/02_react_with_langchain_create_agent/README.md) for the factory, call caps and the starved final call.
- [M24 Agentic Workflow Patterns](../m24_agentic_workflow_patterns/mandatory/theory/README.md): lesson 24.1 [Prompt chaining with quality gates](../m24_agentic_workflow_patterns/mandatory/theory/01_prompt_chaining_with_quality_gates/README.md) for workflow versus agent.

### Dataset

The Larkspur Cloud handbook (13 files), its 30-question golden set and a key-fact file for the 15 in-corpus questions used here, in [data/](data/README.md). The run uses 20 questions: 7 lookups, 6 multi-hop, 2 numeric and all 5 out-of-corpus questions.

### Code

`load_handbook`, `load_jsonl`, `tfidf_retriever` and `is_hit` from [src/lab_kit.py](../../src/lab_kit.py), `RecursiveCharacterTextSplitter` from `langchain_text_splitters`, `create_agent` and `ModelCallLimitMiddleware` from `langchain`, and `ChatOllama` from `langchain_ollama`.

### Environment

The course's default environment (`uv run jupyter lab`), or Colab after cloning the repository. Everything runs offline through [Ollama](https://ollama.com) with `qwen2.5:3b` pulled (`ollama pull qwen2.5:3b`). No API keys. Cost is counted in tokens from each reply's `usage_metadata`, not in money, because a local model has no price per token. To get dollars on a hosted model, multiply the token counts by its price page.

## Experiment workflow

The model, the chunks, the retriever (TF-IDF, `k = 4`), the refusal rule and the questions stay fixed. Only who picks the next step changes.

```mermaid
flowchart TD
    load["Load the handbook and 20 golden questions"]
    load --> chunk["Recursive 500 / 50 chunks, TF-IDF k = 4"]
    chunk --> wf["Workflow: retrieve once, answer once"]
    chunk --> ag["ReAct agent: search_handbook tool, cap 6 model calls"]
    wf --> meter["Meter: model calls, tokens in and out, seconds"]
    ag --> meter
    meter --> score["Evidence recall and key-fact correctness"]
    score --> label["Label each failed run"]
    label --> decide["Keep the workflow or the agent"]
```

Extension: the same agent at a cap of 3 model calls.

## Implementation tasks

### 01 Load the data

Load the handbook and the golden set from `data/larkspur/`, split the handbook with the recursive splitter at 500 characters and 50 of overlap, and build one TF-IDF retriever at `k = 4`. Both systems share it.

### 02 Count calls and tokens

Write a callback that counts chat-model calls and adds up `input_tokens` and `output_tokens` from each reply's `usage_metadata`. It is the `Meter` from the M24 lab. Pass a fresh one in `config` for every run.

### 03 Build the workflow

Retrieve the top 4 chunks for the question and make one model call that answers from them, or replies exactly `I don't know.` when they do not hold the answer.

```python
ChatOllama(model="qwen2.5:3b", temperature=0)
```

### 04 Build the agent

Wrap the same retriever as a `search_handbook` tool and give it to `create_agent` with the same refusal rule, plus a line telling it to search again with other words when the first results miss. Cap it, and have the tool log every chunk it returns so you can score evidence over all its searches.

```python
create_agent(model=llm, tools=[search_handbook], system_prompt=AGENT_PROMPT,
             middleware=[ModelCallLimitMiddleware(run_limit=6, exit_behavior="end")])
```

### 05 Score every run

Evidence recall is the share of a question's evidence spans found in any retrieved chunk. On in-corpus questions, check the answer against the reference answer: `data/key_facts.json` lists each reference answer's facts as regular expressions, and the answer is correct when it matches all of them and is not the refusal. On out-of-corpus questions, only the refusal is correct. Give each failed run one label: stopped at the call cap, answered without searching, answered an out-of-corpus question, refused an answerable question, or wrong or incomplete answer. Then print every reply and read a few verdicts yourself.

*New here:* the key-fact file and its regular expressions. Lesson 22.5 scores synthesis with "an LLM judge or a reference answer", and this is the reference-answer side, a few lines of `re.search`. We tried a `llama3.2:3b` judge first. It failed correct answers such as "A Starter account can run up to 3 servers" and passed a reply about rebooting for the outage question, so the key-fact check replaced it.

### 06 Compare and decide

Put the two systems side by side: mean and largest model calls, mean tokens, mean seconds, evidence recall, correct answers and failed runs. Then read the per-question rows where they disagree.

### 07 Extension: a tighter cap

Run the agent again with `run_limit=3` and add it as a third row. Count the runs that stop at the cap, and check whether their evidence was already in the message list.

## Record results

| System | Mean model calls | Largest model calls | Mean tokens in | Mean tokens out | Evidence recall | Correct of 20 | Failed runs | Failure kinds |
|---|---|---|---|---|---|---|---|---|
| Workflow | 1 | 1 | | | | | | |
| ReAct agent, cap 6 | | | | | | | | |
| ReAct agent, cap 3 (extension) | | | | | | | | |

Model calls and tokens come from the meter. Evidence recall is over the 15 in-corpus questions. Failure kinds lists the labels from task 05 with their counts.

## Done when

- Your table has the workflow row and the agent row, on the same 20 questions, model and retriever.
- Every failed run has one label, and you can name the question behind each one.
- You can say how many more model calls and tokens the agent spent per question, and what it bought.
- You can say which design you keep for this task and why, from the per-question rows.

## Common mistakes

### Changing more than the driver

A different prompt, `k` or model in the agent turns the comparison into two changes at once.

### Counting only the answers

A run stopped by the cap or answered without a search can still read well. Lesson 22.5 asks you to count those runs separately.

### Trusting a grader you have not read

A small judge model, or a key-fact pattern that is too loose, can pass a wrong answer. Read the replies behind a sample of verdicts before you compare the rows.

### Reading seconds as latency

The runs share one local Ollama server, so the seconds show which system is slower, not how fast either would be in production.

## Interview angle

"When would you build an agent instead of a fixed workflow?"

When the next step depends on what the last one found, such as a second search worded from the first result. If you can draw the steps before the request arrives, a workflow is cheaper, easier to test and fails at a node you named. Measure both on a golden set before you pay for the loop.

## Worked solution

The worked solution is [solution/p06_exercise_solution.ipynb](solution/p06_exercise_solution.ipynb) ([open in Colab](https://colab.research.google.com/github/Sourav692/rag-agents-engineering/blob/main/p06_agent_foundations/exercise/solution/p06_exercise_solution.ipynb)). Locally, open it from `exercise/solution/` so `../data/` resolves, and run it top to bottom with the default environment and Ollama running. In Colab, clone the repository first, because the notebook reads the corpus and `src/lab_kit.py` from it, and point `ChatOllama` at an Ollama server you can reach.

Our run, 28 November 2026, qwen2.5:3b through Ollama 0.40.6, langchain 1.4.7, langgraph 1.2.18, langchain-ollama 1.1.0 and scikit-learn 1.9.1, offline.

| System | Mean model calls | Largest model calls | Mean tokens in | Mean tokens out | Evidence recall | Correct of 20 | Failed runs | Failure kinds |
|---|---|---|---|---|---|---|---|---|
| Workflow | 1 | 1 | 360 | 29 | 0.90 | 15 | 5 | 3 refused an answerable question, 2 wrong or incomplete |
| ReAct agent, cap 6 | 1.85 | 2 | 676 | 80 | 0.77 | 13 | 8 | 3 answered without searching, 3 wrong or incomplete, 2 refused an answerable question |
| ReAct agent, cap 3 (extension) | 1.85 | 2 | 676 | 80 | 0.77 | 13 | 8 | the same 8 runs as cap 6 |

The agent spent about twice the tokens per question (756 against 389) and got two fewer answers right. It never searched twice. Every run made one search or none, so no run used more than 2 model calls, and neither cap ever fired. The cap 3 row is identical to the cap 6 row for that reason. The loop that lesson 23.1 measures, a second search worded from the first result, did not happen once with this 3B model.

The failures differ in kind. The agent answered three questions without calling the tool. On g03 and g23 it replied "I don't know." from nothing, although the workflow's single retrieval found the evidence and answered both, so its evidence recall drops to 0.77 against the workflow's 0.90. On g26, an out-of-corpus question, the same skipped search happened to give the right refusal, so it counts as correct and as a failed run. On g15 and g21 it searched, got the evidence back, and still said the passages did not answer. The workflow's three failures were refusals with the evidence in front of it (g09, g18, g20). The agent answered g09 and g18 from the same chunks, which accounts for most of its wins.

Neither system could answer g02, "What happens if my server goes down?". Its retrieval returns the reboot passages and no evidence, and the agent, which could have searched again with other words, accepted the first result. g20 needs two passages and both systems refused. The seconds column (0.42 against 1.36 mean seconds, in the notebook) only shows that the agent is slower on a shared local server.

The workflow stays. On this task the agent paid for a second model call on almost every question and did not use the loop that would justify it. The one question where a second search could help, g02, is better fixed in retrieval (lesson 23.2's fixes, most effective first) than by raising the cap. All 5 out-of-corpus questions were refused by both systems.

Back to the part: [README.md](../README.md)
