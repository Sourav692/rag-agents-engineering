# Exercise: one question through two providers

## Problem statement

Larkspur Cloud's support team is choosing the model behind its handbook assistant. Two providers are on the shortlist. Before anyone runs a large evaluation, you send one customer question through both, with the same prompt and the same settings, and record what each answer costs, how long it takes and whether it is right.

The rule you apply comes from lessons 2.1 and 2.3: put both providers behind one function so that only the model name changes, and read cost from the token counts the response reports, never from the length of the reply.

## What you will learn

- Write one wrapper over two providers that raises on a model it does not know.
- Send the same messages to both models and change nothing else.
- Time each call, and keep the seconds spent loading weights out of the model's speed.
- Price an answer from its reported input and output tokens.
- Check an answer against the reference facts, not only by reading it once.

## Before you start

### Lessons

- [M02 LLM Provider APIs & Model Selection](../m02_llm_apis_and_model_selection/mandatory/theory/README.md): lesson 2.1 [Calling commercial LLM APIs](../m02_llm_apis_and_model_selection/mandatory/theory/01_calling_commercial_llm_apis_openai_and_gemini/README.md) for messages, `usage` and the one-function wrapper, lesson 2.2 [Open-source LLMs via Hugging Face Inference and locally](../m02_llm_apis_and_model_selection/mandatory/theory/02_open_source_llms_via_hugging_face_inference_and_locally/README.md) for who runs the weights and how to price an open model, and lesson 2.3 [Reasoning vs non-reasoning models](../m02_llm_apis_and_model_selection/mandatory/theory/03_reasoning_vs_non_reasoning_models/README.md) for the cost arithmetic.
- [M03 Hugging Face Models & Gradio Demos](../m03_hugging_face_models/mandatory/theory/README.md): lesson 3.2 [Pipelines, tokenization and pretrained models](../m03_hugging_face_models/mandatory/theory/02_pipelines_tokenization_and_pretrained_models/README.md) for why the same text is a different number of tokens to each model.
- [M01 Python & Data Toolkit Refresher](../m01_python_data_refresher/mandatory/theory/README.md): lesson 1.3 [NumPy, pandas and Matplotlib](../m01_python_data_refresher/mandatory/theory/03_numpy_pandas_and_matplotlib/README.md) for the results table and its `groupby`.

### Dataset

The Larkspur Cloud handbook and its 30-question golden set, in [data/](data/README.md). The exercise uses one question, `g01`, "How long does a refund take?", with its two evidence spans as context and its reference answer for scoring.

### Code

`load_jsonl` from [src/lab_kit.py](../../src/lab_kit.py), `ChatOllama` from `langchain_ollama`, `time.perf_counter` and pandas.

### Environment

The course's default environment (`uv run jupyter lab`) and a local [Ollama](https://ollama.com) server with both models pulled: `ollama pull qwen2.5:3b` and `ollama pull llama3.2:3b`. No API keys. The two providers are two open models from two vendors, Alibaba's Qwen and Meta's Llama, both served on your machine by Ollama. They stand in for two paid providers. If you have keys, point the wrapper at two hosted APIs and keep every other step.

## Experiment workflow

The question, the context, the system message, `temperature` and the reply cap stay fixed. Only the model name changes.

```mermaid
flowchart TD
    load["Load g01 and its evidence spans"]
    load --> prompt["Build one system and user message pair"]
    prompt --> wrap["ask(model): one wrapper, raises on an unknown model"]
    wrap --> a["qwen2.5:3b"]
    wrap --> b["llama3.2:3b"]
    a --> calls["6 calls each, models alternating, load time kept per call"]
    b --> calls
    calls --> table["Per model: seconds without loading, tokens, cost, facts stated"]
    table --> decide["Pick a provider, or say what one question cannot tell you"]
```

Extension: run the same loop on five more golden questions and see whether the faster model stays the more accurate one.

## Implementation tasks

### 01 Load the question

Load the golden set from `data/larkspur/golden.jsonl` and take `g01`. Print its question and its reference answer.

### 02 Build one prompt

Write a system message that tells the model to answer only from the context, in one or two sentences. Put the two evidence spans and the question in the user message. Both models get exactly these messages.

### 03 Write one wrapper

Write `ask(model)` that sends the messages to the named model and returns the reply text, the seconds the call took and the input and output token counts. It must raise on a model name it does not know. Call it once with a typo to check.

```python
ChatOllama(model="qwen2.5:3b", temperature=0, num_predict=200)
reply.usage_metadata  # {"input_tokens": ..., "output_tokens": ...}
```

*New here:* `ChatOllama` is LangChain's client for a local Ollama server, and `usage_metadata` is where LangChain puts the token counts. LangChain itself comes in M06. Here it plays the part of `get_completion`'s provider branch from lesson 2.1.

### 04 Time the calls

Wrap the call in a timer. Make six calls to each model, alternating the two, and keep the load time of every call. Read each model's speed only from the calls that loaded nothing.

```python
start = time.perf_counter()
reply = client.invoke(messages)
seconds = time.perf_counter() - start
```

*New here:* no lesson in this part times a call. `time.perf_counter()` is the standard library's clock for measuring short intervals. Any call can include loading the model's weights into memory. That happens on the first call, and again after the server evicts the model to make room for another. Ollama reports that part as `load_duration` in `response_metadata`, in nanoseconds.

### 05 Price each answer

Cost is input tokens times the input price plus output tokens times the output price, each per million (lesson 2.3). Local models have no bill, so use one stand-in price for both: notebook 03a's `gpt-4o-mini` prices, $0.15 in and $0.60 out per million tokens. Scale the cost to 10,000 answers so the numbers are readable, as lesson 2.4 does.

### 06 Score the answers

The reference answer holds two facts: refunds take 5 to 10 business days, and an annual plan can get a full refund within 30 days if it used less than 100 GB of outbound traffic. Check each answer for both facts, and read every distinct answer each model gave.

### 07 Decide

Fill the table and say which provider you would pick for this question and why. Then say what one question cannot tell you.

## Record results

| Model | Calls | Calls that loaded weights | Seconds spent loading | Median call without loading (s) | Input tokens | Output tokens | Cost per 10,000 answers (USD) | States 5 to 10 days | States the 30-day annual rule |
|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:3b | 6 | | | | | | | | |
| llama3.2:3b | 6 | | | | | | | | |

The median is over the calls whose load time was under 0.1 seconds. Input tokens are the same on every call for one model, because the prompt does not change. Cost uses the stand-in price, so it differs between the two rows only through the token counts.

## Done when

- Your table has a row for each model, with the seconds spent loading weights kept apart from the median call.
- Your wrapper raises on a model name it does not know, and you have seen it raise.
- You can say why the two models report different input token counts for the same prompt.
- You can say which model you would pick for this question, from the answer first and the speed and cost second.
- You can name two things a single question cannot tell you about the choice.

## Common mistakes

### Counting load time as speed

A call that loads the model's weights measures the server, not the model. On a shared server that can happen on any call, not only the first, so check every call's load time.

### Estimating cost from the reply text

Bill from the reported input and output tokens. The prompt is most of the tokens here, and each model counts it with its own tokenizer (lesson 3.2).

### Changing two things at once

For example the model and the system message. Then the row cannot say which change moved it.

### Trusting one reading

A quick read can miss a dropped fact. Check the answer against each fact of the reference, and read every distinct answer, not only the first.

### Calling a stand-in a price

The local models have no bill. The cost column shows how token counts differ, and a real choice needs each provider's own price sheet.

## Interview angle

"How would you choose between two LLM providers for a new feature?"

Put both behind one interface so that only the model name changes. Send the same prompts with the same settings, then compare the answers against reference facts first and the latency and the cost from reported tokens second. Keep the time spent loading weights out of the latency numbers. Use enough real questions that one flipped answer does not decide it.

## Worked solution

The worked solution is [solution/p01_exercise_solution.ipynb](solution/p01_exercise_solution.ipynb) ([open in Colab](https://colab.research.google.com/github/Sourav692/rag-agents-engineering/blob/main/p01_ai_engineering_foundations/exercise/solution/p01_exercise_solution.ipynb)). Locally, open it from `exercise/solution/` so `../data/` resolves, and run it top to bottom with the default environment and Ollama running. Colab has no Ollama server, so there you replace `ChatOllama` with a hosted chat model and keep the other cells.

Our run, 28 November 2026, qwen2.5:3b and llama3.2:3b through Ollama 0.40.6, langchain-ollama 1.1.0 and pandas 2.3.3, offline.

| Model | Calls | Calls that loaded weights | Seconds spent loading | Median call without loading (s) | Input tokens | Output tokens | Cost per 10,000 answers (USD) | States 5 to 10 days | States the 30-day annual rule |
|---|---|---|---|---|---|---|---|---|---|
| qwen2.5:3b | 6 | 1 | 11.20 | 1.88 | 112 | 47 | 0.45 | yes | yes |
| llama3.2:3b | 6 | 1 | 41.96 | 0.38 | 120 | 18 | 0.29 | yes | no |

Both models gave the same answer on all six calls, as expected at `temperature` 0. qwen2.5:3b answered "A full refund takes 5 to 10 business days to appear on your statement. For an annual plan, a full refund within 100 GB of outbound traffic usage is available within 30 days of purchase." Both facts are there, though the second sentence is clumsy. llama3.2:3b answered "A refund typically takes 5 to 10 business days to appear on your statement." It drops the annual-plan rule, which is half the reference answer.

llama3.2:3b is about five times faster per call and about a third cheaper per answer, mostly because its answer is shorter: 18 output tokens against 47. The input counts differ, 112 against 120, for the same two messages. Each model counts them with its own tokenizer and wraps them in its own chat template. For this question we pick qwen2.5:3b, because a faster answer that leaves out the annual-plan rule sends that customer to a support ticket.

The timings show why load time is kept per call. The server was shared with other jobs. Each model loaded its weights once, and not on the same call: llama3.2:3b on call 0 and qwen2.5:3b on call 1, after the server had swapped it out. qwen2.5:3b's call 0 also took 461 seconds with no loading at all. That call waited in the server's queue, which `load_duration` does not see, and it is why the median, not the mean, is the speed column. One question cannot say whether the faster model drops facts on other questions too, or what either provider would really charge.

Back to the part: [README.md](../README.md)
