# CiteRAG — Research Paper Question-Answering Assistant

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/ZeMe1/CiteRAG/blob/main/CiteRAG_Final.ipynb)

**INF 376 Natural Language Processing · Fall 2026 · Track E (RAG)**

CiteRAG is a clean, minimal Retrieval-Augmented Generation (RAG) system over **300 recent arXiv `cs.CL` (NLP) abstracts** (published December 15–17, 2026). It answers natural-language research questions strictly from retrieved abstracts, cites the exact source paper (`[paper_id]`), and replies `"Not found"` instead of hallucinating when the answer is absent from the collection.

---

## Results Summary (100 Held-Out Test Questions)

| System | Hit@1 (88) | Hit@3 (88) | Answer Correctness (All 100) | Grounded (88) | Unanswerable (12) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Baseline (LLM alone)** | — | — | **12 / 100 (12.0%)** | 6 / 88 (6.8%) | 6 / 12 (50.0%) |
| **2. BM25 + LLM (`k=3`)** | 43 / 88 (48.9%) | 63 / 88 (71.6%) | **73 / 100 (73.0%)** | 61 / 88 (69.3%) | 12 / 12 (100.0%) |
| **3. Embeddings + LLM (`k=3`)** | **55 / 88 (62.5%)** | **68 / 88 (77.3%)** | **77 / 100 (77.0%)** | **65 / 88 (73.9%)** | **12 / 12 (100.0%)** |

* **Plain-language synonym queries (`48` items):** `Embeddings + LLM` beats `BM25 + LLM` by **`+16.6` percentage points** (`85.4%` vs `68.8%`).
* **Unanswerable & metric-substitution traps (`12` items):** `0%` hallucinations in both RAG setups (`12/12` correct `"Not found"`), versus `50.0%` hallucination rate in the ungrounded LLM baseline.

---

## Repository Structure

* `CiteRAG_Final.ipynb` — **Main submission notebook** with saved outputs, top-to-bottom execution, full evaluation tables, 23-error diagnostic breakdown, conclusions, and Live Demo cell.
* `config.py` — Unified paths, constants, and secure `GEMINI_API_KEY` loader (`Colab Secrets` → local `.env`).
* `collect_data.py` — Reproducible arXiv `cs.CL` abstract collector with cleaning and freeze guard.
* `rag.py` — `BM25Okapi` index, `all-MiniLM-L6-v2` dense embedding index, and 3 QA functions (`ask_baseline`, `ask_bm25`, `ask_embeddings`).
* `evaluate.py` — Single-pass held-out test runner and summary table printer.
* `main.py` — Interactive CLI assistant for terminal testing in PyCharm.
* `data/papers.csv` — Frozen corpus of 300 December 2026 arXiv `cs.CL` abstracts.
* `data/test_questions.csv` — Frozen 100-question evaluation benchmark.
* `results/graded_predictions.csv` — All 300 logged system answers with hand-checked `0/1` scores and error categories.
* `results/error_analysis.md` — Full breakdown of all 23 errors of `Embeddings + LLM` and quantified conclusions.
* `docs/slides_and_defense_guide.md` — Ready-to-use 10-slide presentation content and team defense Q&A guide.

---

## Running in Google Colab (Recommended for Defense)

1. Click **[Open in Colab](https://colab.research.google.com/github/ZeMe1/CiteRAG/blob/main/CiteRAG_Final.ipynb)** (the notebook automatically downloads `data/` and `results/` from GitHub if missing).
2. Open the **Secrets** tab (key icon on the left sidebar), add a secret named **`GEMINI_API_KEY`**, paste your Gemini API key, and toggle **Notebook access** ON.
3. Click **`Runtime → Run all`**, then use the final **Live Demo** cell (`demo_ask(...)`) for live defense questions.

---

## Running Locally (PyCharm / Terminal)

```powershell
pip install -r requirements.txt
Copy-Item .env.example .env   # Paste GEMINI_API_KEY=... into .env
python evaluate.py            # Print Results Table & Error Analysis Summary
python main.py                # Launch interactive Q&A in terminal
```
