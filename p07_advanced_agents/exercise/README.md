# Exercise: a developer, a tester and a gate

## Problem statement

Larkspur Cloud wants a small function that works out the SLA credit a customer is owed after an outage. You give the job to a deep agent with two sub-agents. The tester writes the pytest tests from the spec, and the developer writes the function. After each iteration you run the tests yourself, outside the agent, and send the result back. A cap in code stops the loop. When the loop ends, you check the work against the spec by hand, and nothing leaves the workspace until it passes an approval gate.

The rule you apply comes from lessons 26.1 and 26.2: the tests are the reward signal, but a test result is only evidence about the tests. Before you blame the developer or the tester, check both against a reference you wrote yourself.

## What you will learn

- Build a deep agent with a developer and a tester sub-agent, and route between them with a counter and a cap in code.
- Run the tests outside the agent and log one row per iteration: who was called, whether the code changed and what pytest said.
- Decide which side is wrong when the tests fail, with the spec's own examples and a hand-written reference.
- Put a fail-closed approval gate, bound to a fingerprint, between the agent's workspace and the rest of your system.
- Explain what a small model does inside a harness built for a large one.

## Before you start

### Lessons

- [M26 Coding, Computer-Use & Deep Agents](../m26_coding_computer_use_and_deep_agents/mandatory/theory/README.md): lesson 26.3 [Deep agents: orchestrator, sub-agents, skills and long-term memory](../m26_coding_computer_use_and_deep_agents/mandatory/theory/03_deep_agents_orchestrator_sub_agents_skills_and_long_term_memory/README.md) for `create_deep_agent`, the `task` tool and what `FilesystemBackend(virtual_mode=True)` does and does not do, lesson 26.1 [Applied ReAct](../m26_coding_computer_use_and_deep_agents/mandatory/theory/01_applied_react_web_research_swe_and_computer_use_agents/README.md) for tests as the reward signal, and the optional lesson 26.2 [Developer vs tester agents](../m26_coding_computer_use_and_deep_agents/optional/theory/02_developer_vs_tester_agents/README.md) for the pure router, the cap and checking against a reference.
- [M25 Planning, Reflection & Reasoning Patterns](../m25_planning_reflection_reasoning/mandatory/theory/README.md): lesson 25.3 [Reflection and Reflexion agents](../m25_planning_reflection_reasoning/mandatory/theory/03_reflection_and_reflexion_agents/README.md), and the optional lesson 25.5 [Self-Discover and reflective code generation](../m25_planning_reflection_reasoning/optional/theory/05_self_discover_and_reflective_code_generation/README.md) for execution as the critic.
- [M27 Human Approval & Applied Single-Agent Builds](../m27_human_approval_applied_agents/mandatory/theory/README.md): lesson 27.1 [Dry-run harness and human approval](../m27_human_approval_applied_agents/mandatory/theory/01_dry_run_harness_and_human_approval/README.md) for the fail-closed decision and the fingerprint check.

### Dataset

The spec for one function, `sla_credit(availability, server_charges)`, with three rules from the handbook, two input checks, six worked examples and a request for tests, in [data/](data/README.md). The Larkspur handbook is copied beside it, and the agents see its SLA page.

### Code

`create_deep_agent` and `FilesystemBackend` from `deepagents`, `ChatOllama` from `langchain_ollama`, and `subprocess` to run pytest in the workspace. Nothing from `src/` is needed.

### Environment

The course's default environment (`uv run jupyter lab`) and a local [Ollama](https://ollama.com) server with `qwen2.5:3b` pulled (`ollama pull qwen2.5:3b`). The extension also uses `llama3.2:3b`. Everything runs offline: no API keys and no hosted service. The notebook runs model-written code with your user's permissions, so run it in a throwaway environment.

## Experiment workflow

The spec, the prompts, the model, the cap and the test command stay fixed. Only the loop's round number changes, and with it the message the router sends.

```mermaid
flowchart TD
    spec["Copy the spec into a temporary workspace"]
    spec --> r1["Round 1: tester writes test_credit.py, developer writes credit.py"]
    r1 --> run["Run pytest outside the agent"]
    run --> log["Log the round: sub-agents called, credit.py changed, pytest summary"]
    log --> pass{"Tests pass?"}
    pass -->|no, under the cap| fix["Next round: developer gets the pytest report"]
    fix --> run
    pass -->|yes, or cap reached| check["Check credit.py on 9 spec cases and the tests against a reference"]
    check --> gate["Approval gate: fail closed, fingerprint checked"]
```

Extension: the same loop with `llama3.2:3b`, in a new workspace.

## Implementation tasks

### 01 Make a workspace

Copy `../data/spec.md` and the handbook's SLA page into a temporary folder. The agents see only that folder, and the files in `data/` are never touched.

### 02 Build the deep agent

Create an orchestrator with `create_deep_agent` and a `FilesystemBackend` rooted at the workspace in virtual mode. Give it two sub-agents: a developer that owns `/credit.py` and a tester that owns `/test_credit.py`. Tell each one the exact file path to write and what must not go in it.

```python
ChatOllama(model="qwen2.5:3b", temperature=0, num_ctx=8192, num_predict=1500)
FilesystemBackend(root_dir=workdir, virtual_mode=True)
```

*New here:* a sub-agent only sees the `description` the orchestrator writes, and a 3B orchestrator writes thin ones. Pass each sub-agent as a compiled sub-agent (`{"name", "description", "runnable"}`) whose runnable adds the spec, its previous file and the latest evidence to that description before it calls a small deep agent of its own. Because `write_file` refuses to overwrite, the wrapper deletes the old file after putting it in the brief, and puts it back if the sub-agent writes nothing.

### 03 Run the tests outside the agent

Run pytest in a fresh process in the workspace, with a timeout, no keyboard and no keys in its environment. The exit code is the result. The agent's own claims are not.

```python
[sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--tb=line", "test_credit.py"]
```

### 04 Loop with a cap and log every iteration

Round 1 asks the orchestrator to call the tester and then the developer. Every later round asks it to call the developer, whose brief now holds the pytest report. Stop on a zero exit code or after 5 iterations. Log the sub-agents the orchestrator really called, whether `credit.py` changed and the pytest summary.

*New here:* give each round a fresh `thread_id`. The router in code already holds the state, and a fresh thread stops one malformed model reply from failing every later round.

### 05 Check both sides against the spec

Run the spec's six worked examples and three out-of-range inputs against the agent's `credit.py`, typed in from the spec by you. Then run the tester's tests against a five-line reference `credit.py` you wrote yourself, in a separate folder. A test that fails against the reference contradicts the spec, and no developer round can fix it.

### 06 Route the disagreement

If the reference fails some of the tester's tests, send the tester one or two more rounds with the reference report. If the reference passes them all, the code is at fault, and the developer has already had its rounds.

### 07 Gate the hand-off

Build a preview of `credit.py`: its SHA-256 fingerprint, whether the tests pass and the spec-check score. A scripted reviewer answers `approve` only when both checks are clean. Accept only the exact word `approve` after stripping spaces and lowercasing. Before copying the file out, recompute its fingerprint and refuse if it changed. Plant both failures: a list of loosely typed answers, and one line appended to the file after a planted approval.

### 08 Extension: a second model

Repeat tasks 01 to 05 with `llama3.2:3b` in a new workspace and compare where each model breaks.

## Record results

| Round | Sub-agents called | credit.py | Pytest summary |
|---|---|---|---|
| Iteration 1 | | | |
| Iteration 2 | | | |
| Iteration 3 | | | |
| Iteration 4 | | | |
| Iteration 5 (cap) | | | |
| Spec check, 9 cases | none | final version | |
| Tester's tests against the reference | none | reference | |

Sub-agents called lists the `task` calls the orchestrator made in that round. The credit.py column says whether the file is a new version or unchanged. The last two rows hold the spec-check score (right out of 9) and the pytest summary against your reference.

## Done when

- Your log has one row per iteration, up to the cap, with the sub-agents called and the pytest summary that the environment returned.
- You have the spec-check score for the final `credit.py` and the result of the tester's tests against your reference.
- You can say whether the developer or the tester was wrong, and quote the line that shows it.
- Your gate refuses a file edited after approval and every answer except `approve`.

## Common mistakes

### Trusting the agent's last message

The sub-agents often say a file was written when it was not, or that it is correct when it is not. Read the workspace and the pytest exit code instead.

### A cap in the prompt

"Stop after five tries" in a prompt is a request. The cap belongs in the loop that calls the agent (lesson 26.2).

### Blaming the developer for a bad test

A red run says the code and the tests disagree. Only a check you wrote yourself says which one is wrong.

### A lenient gate

If "yes" or "approved" counts as approval, the gate approves what a reviewer half-meant (lesson 27.1).

### Calling the backend a sandbox

Virtual mode blocks `..` and nothing else. The tests here run with your user's permissions (lesson 26.3).

## Interview angle

"Your coding agent says the tests pass. What do you check before you merge its change?"

Run the tests myself, outside the agent, and read the exit code. Check the tests against the spec, because the agent may have written them too. Diff the files for edits no test asked for. Then put the change behind an approval that is bound to the exact bytes the reviewer saw.

## Worked solution

The worked solution is [solution/p07_exercise_solution.ipynb](solution/p07_exercise_solution.ipynb) ([open in Colab](https://colab.research.google.com/github/Sourav692/rag-agents-engineering/blob/main/p07_advanced_agents/exercise/solution/p07_exercise_solution.ipynb)). Locally, open it from `exercise/solution/` so `../data/` resolves, with Ollama running and both models pulled. Colab has no Ollama server, so there the notebook runs only if you install and start Ollama in the runtime first.

Our run, 28 November 2026, qwen2.5:3b and llama3.2:3b through Ollama, deepagents 0.7.32, langgraph 1.2.18, langchain-ollama 1.1.0 and pytest 9.2.0, offline.

| Round | Sub-agents called | credit.py | Pytest summary |
|---|---|---|---|
| Iteration 1 | tester, developer | new version | 5 failed, 2 passed |
| Iteration 2 | developer | new version | 5 failed, 2 passed |
| Iteration 3 | developer | new version | 5 failed, 2 passed |
| Iteration 4 | developer | unchanged | 5 failed, 2 passed |
| Iteration 5 (cap) | developer | unchanged | 5 failed, 2 passed |
| Spec check, 9 cases | none | final version | 3 of 9 right |
| Tester's tests against the reference | none | reference | 7 passed |

The tests never passed, and the cap stopped the loop after 5 iterations of 3 to 9 seconds each. The orchestrator called the right sub-agent in every round, so the routing in code worked. The failure is in the developer.

The tester's 7 tests were right: all 7 pass against the reference. The developer's code was wrong from the first round. It read availability as a fraction, with the check `if availability < 0 or availability > 1: raise ValueError(...)`, so every real input such as 99.94 raised `ValueError`. The 2 passing tests are the two out-of-range cases, which pass only because everything raises. Each pytest report showed the error, and none of the three new versions the developer wrote fixed it. By iteration 5 its file held only that check and no return path. The spec check scores it 3 of 9, the three inputs that should raise.

Because the tests agreed with the reference, step 06 sent no tester rounds. The gate rejected the file, since neither check was clean, and nothing was promoted. The planted checks behaved as lesson 27.1 says: `approve` and ` Approve ` approved, `approved`, `yes` and `reject` did not, and the planted approval refused the file once one line was appended, then promoted the unedited copy (the notebook deletes that copy, because a planted approval is not a real one).

In the extension, `llama3.2:3b` failed earlier. Its tester never wrote `/test_credit.py` at the workspace root in 5 rounds, so pytest found no file each time. Its developer's `credit.py` returned 10% for every availability below 99.95, never 25%, and had no input checks, which scores 4 of 9.

Runs at temperature 0 still vary slightly between tries. In our trial runs before this one, a developer round once wrote a correct `credit.py`, and once the tester wrote `ValueError` tests for 0 and 100, which the spec allows. Read your own log before you compare it with ours.

Back to the part: [README.md](../README.md)
