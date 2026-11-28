# Exercise: a measured baseline and two chunkings

## Brief

Larkspur Cloud wants its handbook assistant to stop giving half-answers. Before anyone changes the pipeline, you build the retrieval half of the baseline over the handbook, record its recall at k on the golden set, and then test one change: a different way of cutting the text into chunks. You keep the change only if it helps without breaking a question the baseline already answered.

Offline: TF-IDF retrieval, no model calls and no API keys.

## Before you start

- [M10 Why RAG & the RAG Lifecycle](../m10_rag_lifecycle/mandatory/theory/README.md): lesson 10.2 [Indexing from scratch with TF-IDF and nearest neighbours](../m10_rag_lifecycle/mandatory/theory/02_indexing_from_scratch_with_tf_idf_and_nearest_neighbours/README.md) for top-k retrieval, and lesson 10.5 [The RAG lifecycle and a measured baseline](../m10_rag_lifecycle/mandatory/theory/05_the_rag_lifecycle_and_a_measured_baseline/README.md) for hit rate, recall at k, MRR and the baseline loop.
- [M12 Chunking Strategies](../m12_chunking/mandatory/theory/README.md): lesson 12.1 [Splitter fundamentals](../m12_chunking/mandatory/theory/01_splitter_fundamentals_character_recursive_token_and_structure_aware/README.md) for chunk size, overlap and boundary cuts, and lesson 12.4 [Choosing chunk size empirically](../m12_chunking/mandatory/theory/04_choosing_chunk_size_empirically_retrieval_quality_faithfulness_latency/README.md).
- Data: the Larkspur Cloud handbook (13 files) and its 30-question golden set, in [data/](data/README.md). 25 questions have evidence spans. The other 5 are out of corpus and are not scored for retrieval.
- Code: `load_handbook`, `load_jsonl`, `tfidf_retriever`, `hit_rate`, `recall_at_k`, `mrr` and `is_hit` from [src/lab_kit.py](../../src/lab_kit.py), and the splitters from `langchain_text_splitters`.

## Steps

1. Load the handbook and the golden set from `data/larkspur/`.
2. Split every handbook file with `RecursiveCharacterTextSplitter` at `chunk_size=500` and `chunk_overlap=50`.
3. Build a TF-IDF retriever over the chunks with `tfidf_retriever(chunks, k=4)`, and retrieve for every golden question. Keep the results as a map from question id to the retrieved chunks, in rank order.
4. Score the results with `hit_rate`, `recall_at_k` and `mrr`. This is your baseline row.
5. Split the handbook again with `CharacterTextSplitter(separator="", chunk_size=500, chunk_overlap=50)`, a fixed-size split that ignores blank lines, line breaks and spaces. *New here:* lesson 12.1 describes this behaviour for the pure token splitter, and `separator=""` gives the same cut in characters.
6. Repeat steps 3 and 4 with the new chunks. Change nothing else: same `k`, same retriever, same questions.
7. List every question where the two chunkings disagree on a hit. For each one, find the chunk that should have held the evidence and read where it ends.
8. Decide which chunking to keep, using the rule from lesson 10.5: keep a change only if it improves the questions it targets without breaking the others.
9. Extension: run the recursive splitter at `chunk_size=300` and `chunk_overlap=0`, and add it as a third row.

## Record

| Chunking | Chunks | Hit rate | Recall at 4 | MRR | Questions lost against the baseline |
|---|---|---|---|---|---|
| Recursive 500/50 (baseline) | | | | | none |
| Fixed-size 500/50 | | | | | |
| Recursive 300/0 (extension) | | | | | |

## Done when

- Your table has the baseline row and the fixed-size row, both at `k = 4` on the same 25 questions.
- You can name each question the fixed-size split loses and quote where its chunk is cut.
- You can say which chunking you keep and why, from the per-question rows and not only the means.
- You can explain why a 50-character overlap did not save the lost answer.

## Common mistakes

- Comparing means only. A change can raise the average and still break a question, which is why lesson 10.5 asks for the per-question rows.
- Changing two things at once, for example the splitter and `k`. Then the row cannot say which change moved it.
- Setting an overlap shorter than the piece of the answer that gets cut. Overlap only rescues a piece that fits inside it (lesson 12.1).
- Scoring the out-of-corpus questions for retrieval. They have no evidence spans, and `lab_kit` skips them.

## Interview angle

"How would you choose a chunk size for a new corpus?" Answer with this loop: fix a golden set, record a baseline row, change one setting, compare per question, and keep the change only when nothing it did not target gets worse.

## Solution

The worked solution is [solution/p04_exercise_solution.ipynb](solution/p04_exercise_solution.ipynb) ([open in Colab](https://colab.research.google.com/github/Sourav692/rag-agents-engineering/blob/main/p04_rag_foundations/exercise/solution/p04_exercise_solution.ipynb)). Locally, open it from `exercise/solution/` so `../data/` resolves, and run it top to bottom with the default environment (`uv run jupyter lab`). In Colab, clone the repository first, because the notebook reads the corpus and `src/lab_kit.py` from it.

Our run, 28 November 2026, scikit-learn 1.9.1 and langchain-text-splitters 1.1.3, offline:

| Chunking | Chunks | Hit rate | Recall at 4 | MRR | Questions lost against the baseline |
|---|---|---|---|---|---|
| Recursive 500/50 (baseline) | 30 | 0.96 | 0.94 | 0.89 | none |
| Fixed-size 500/50 | 29 | 0.92 | 0.90 | 0.82 | g15 |
| Recursive 300/0 (extension) | 50 | 0.92 | 0.84 | 0.82 | g04 |

The fixed-size split loses g15, "How do I rotate an API key without downtime?". Its chunk ends at "…keys can be rotated from Settings, then API keys, without downtime:", and the rest of the answer, that the old key keeps working for 24 hours, starts the next chunk. That is a boundary cut, and the 50-character overlap is shorter than the cut-off piece. The fixed-size split wins no question back, so it is reverted and recursive 500/50 stays the baseline. Recursive 300/0 loses g04 outright, and finds only one of two evidence spans for g01, g17 and g19, which is why its recall falls further than its hit rate. The baseline row matches the TF-IDF reference in [data/larkspur/README.md](data/larkspur/README.md).

Back to the part: [README.md](../README.md)
