# CiteRAG — Error Analysis & Conclusions

## 1. Results Summary (100 Held-Out Test Questions)

All three systems were evaluated once on the same frozen 100-question benchmark (`88` grounded questions over `300` December 2026 `cs.CL` arXiv abstracts + `12` unanswerable / metric-trap questions) using `gemini-3.1-flash-lite` at `temperature = 0.0` and `top_k = 3`.

| System | Hit@1 (88) | Hit@3 (88) | Correct (All 100) | Grounded (88) | NotFound (12) | Total Errors |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1. Baseline (LLM alone)** | — | — | **12 / 100 (12.0%)** | 6 / 88 (6.8%) | 6 / 12 (50.0%) | 88 |
| **2. BM25 + LLM (k=3)** | 43 / 88 (48.9%) | 63 / 88 (71.6%) | **73 / 100 (73.0%)** | 61 / 88 (69.3%) | 12 / 12 (100.0%) | 27 |
| **3. Embeddings + LLM (k=3)** | **55 / 88 (62.5%)** | **68 / 88 (77.3%)** | **77 / 100 (77.0%)** | **65 / 88 (73.9%)** | **12 / 12 (100.0%)** | **23** |

### Accuracy Breakdown by Question Type

| Question Type | Count | 1. Baseline | 2. BM25 + LLM | 3. Embeddings + LLM |
| :--- | :---: | :---: | :---: | :---: |
| `direct` (explicit method/benchmark names) | 8 | 0 / 8 (0.0%) | **8 / 8 (100.0%)** | 6 / 8 (75.0%) |
| `semantic` (plain-language paraphrases, no rare terms) | 48 | 6 / 48 (12.5%) | 33 / 48 (68.8%) | **41 / 48 (85.4%)** |
| `hard_cluster` (dense competing topics & arithmetic) | 14 | 0 / 14 (0.0%) | **14 / 14 (100.0%)** | 13 / 14 (92.9%) |
| `multi_paper` (cross-paper synthesis across 3–4 papers) | 18 | 0 / 18 (0.0%) | **6 / 18 (33.3%)** | 5 / 18 (27.8%) |
| `unanswerable` (missing facts & metric-substitution traps) | 12 | 6 / 12 (50.0%) | **12 / 12 (100.0%)** | **12 / 12 (100.0%)** |
| **Total** | **100** | **12 / 100 (12.0%)** | **73 / 100 (73.0%)** | **77 / 100 (77.0%)** |

---

## 2. Error Analysis of Best System (`Embeddings + LLM`, 23 Errors)

Out of 100 test questions, our best system (`Embeddings + LLM`) made **23 errors** (`77` correct, `23` incorrect). Decomposing by pipeline stage shows that **20 / 23 errors (87.0%)** originate in **retrieval (`Hit@3 = 0`)**, whereas only **3 / 23 errors (13.0%)** occur in **LLM reading/extraction (`Hit@3 = 1`)**, and **0 / 23 errors (0.0%)** are hallucinations on unanswerable queries.

| Error Group | Pipeline Stage | Count | Share of Errors | Question IDs |
| :--- | :--- | :---: | :---: | :--- |
| **1. Multi-paper `top-k` limit (`k=3`)** | Retrieval (`Hit@3 = 0`) | **13** | **56.5%** | `Q071`–`Q080`, `Q085`, `Q087`, `Q088` |
| **2. Semantic paraphrase retrieval miss** | Retrieval (`Hit@3 = 0`) | **5** | **21.7%** | `Q036`, `Q040`, `Q052`, `Q053`, `Q069` |
| **3. LLM over-abstention / partial extraction** | Reader (`Hit@3 = 1`) | **3** | **13.0%** | `Q019`, `Q033`, `Q050` |
| **4. Rare acronym lexical miss** | Retrieval (`Hit@3 = 0`) | **2** | **8.7%** | `Q001`, `Q002` |
| **Total** | | **23** | **100.0%** | **All 23 errors accounted for** |

---

### Group 1: Multi-Paper `top-k` Capacity & Sub-Topic Competition (13 errors — 56.5%)

Single-vector dense retrieval with a fixed budget of `k = 3` abstracts cannot retrieve all required sources when a question synthesizes `4` papers (`Q071`–`Q080`, `10` errors), and on `3`-paper comparisons (`Q085`, `Q087`, `Q088`, `3` errors) one query vector often gravitates toward a single dominant sub-topic and pulls a near-duplicate distractor into the 3rd slot.

* **Example 1A (`Q073` — 3 of 4 clinical papers found, hard `k = 3` ceiling):**
  * **Question:** *"Compare the main cohorts and datasets across the four clinical decision-support studies on doctor reasoning, UK guidelines, diagnostic memory, and EHR lookup."*
  * **Gold Sources & Reference:** `[2612.29148]` ClinTRACE (1,464 cases), `[2612.29127]` Clinical Arena (156 UK doctors), `[2612.27408]` EviMem (MedDialogRubrics), `[2612.27409]` longitudinal EHR lookup (MIMIC-IV v2.2).
  * **Retrieved Top-3:** `2612.29148`, `2612.29127`, `2612.27408` (`3/4` gold papers retrieved; `2612.27409` cut off at rank > 3).
  * **System Output:** `Not found`
  * **Why it failed:** All three retrieved slots were filled with valid target papers, leaving zero room for the 4th study; because the EHR cohort was missing from context, the strict grounding prompt abstained rather than guessing.
* **Example 1B (`Q087` — 3-paper comparison derailed by sibling speculative-decoding paper):**
  * **Question:** *"Compare the three speculative decoding and constrained JSON generation papers in the collection regarding tree sibling reuse, block feature fusion, and value elision."*
  * **Gold Sources:** `2612.26034` (ReTree), `2612.23699` (DFusion block feature fusion), `2612.26115` (JSON value elision).
  * **Retrieved Top-3:** `2612.26115`, `2612.26034`, and distractor `2612.25909` (*DSpruce: Parallel Block Speculative Decoding*).
  * **System Output:** Compared ReTree `[2612.26034]`, DSpruce `[2612.25909]`, and JSON elision `[2612.26115]`, omitting `[2612.23699]`.
  * **Why it failed:** Dense embeddings mapped *"tree sibling"* + *"block"* onto `DSpruce`, whereas `BM25` matched exact phrase *"sparse feature fusion and slot mixing"* and solved `Q087` correctly.
* **Example 1C (`Q088` — 3-paper mental-health comparison missing clinical de-identification):**
  * **Question:** *"Compare the three mental-health and counseling NLP studies in the collection regarding active-learning depression tweets, evolutionary suicide-risk rationales, and psychiatric interview de-identification."*
  * **Gold Sources:** `2612.29307`, `2612.28504`, `2612.28286` (DIALOG-DeID).
  * **Retrieved Top-3:** `2612.29307`, `2612.28504`, and distractor `2612.26929` (*Human brain maps shape psychological response profiles in LLMs*).
  * **System Output:** `Not found` (because psychiatric interview de-identification was absent from the retrieved trio).

---

### Group 2: Semantic / Indirect Paraphrase Retrieval Miss (5 errors — 21.7%)

Although `Embeddings` beat `BM25` on `semantic` questions (`85.4%` vs `68.8%`), `all-MiniLM-L6-v2` (`384`-dim) missed `5` single-paper queries when the user replaced named entities or technical terms with multi-word geographic or hardware descriptions.

* **Example 2A (`Q053` — geographic circumlocution instead of language name):**
  * **Question:** *"Adapting open Gemma models to a Himalayan tongue spoken by thirty million people lowered bits-per-byte by how much?"*
  * **Gold Source & Reference:** `[2612.23864]` (*Warnan: Nepali Language Adaptation*) — reduced held-out Nepali bits-per-byte by `~31%`.
  * **Retrieved Top-3:** `2612.23549` (Ukrainian/English GGUF), `2612.28904` (Thai/Isan ASR), `2612.24460` (Multilingual TTS).
  * **System Output:** `Not found`
  * **Why it failed:** The small `22M`-parameter MiniLM encoder lacked world-knowledge linking *"Himalayan tongue"* to *"Nepali"*, whereas `BM25` matched rare tokens `"thirty million people"` and `"bits-per-byte"` directly in `[2612.23864]`.
* **Example 2B (`Q040` — hardware paraphrase pulled an autonomous-driving distractor):**
  * **Question:** *"In first-person wearable video descriptions written by multiple people, how often does picking just one rater flip the winner?"*
  * **Gold Source & Reference:** `[2612.25726]` (*Quorum: Egocentric Video Captioning*) — in `one-third` of cases.
  * **Retrieved Top-3:** `2612.27802` (body-movement emotion), `2612.24710` (LadderTox moderation), `2612.25011` (BADAS-3-Edge dashcam driving model).
  * **System Output:** `Not found`
  * **Why it failed:** MiniLM did not bridge *"first-person wearable video"* to academic *"egocentric video"* closely enough, ranking human-annotator disagreement (`2612.27802`) and dashcam video (`2612.25011`) higher.
* **Example 2C (`Q069` — dense linear-attention cluster competition):**
  * **Question:** *"Does placing the query before long texts help recurrent fixed-state models remember facts out of the box?"*
  * **Gold Source & Reference:** `[2612.25687]` (*Knowing the Questions before the Exam*) — No, recall drops out of the box before LoRA adaptation.
  * **Retrieved Top-3:** `2612.23920` (hybrid recurrent-attention memory), `2612.24831` (SpillKV hybrid LLMs), `2612.28931` (InMem streaming video).
  * **System Output:** `Not found`

---

### Group 3: LLM Strict-Prompt Over-Abstention & Partial Extraction (3 errors — 13.0%)

In all `3` cases, `Embeddings` retrieved the exact target paper at **Rank 1 (`Hit@1 = 1`)**, yet the final answer failed due to overly conservative abstention or incomplete aggregation by `gemini-3.1-flash-lite`.

* **Example 3A (`Q019` — false `"Not found"` due to hypernym mismatch):**
  * **Question:** *"What share of microblog posts showed signs of sadness in the active human-assisted mental health study?"*
  * **Gold Source & Reference:** `[2612.29307]` (retrieved at **Rank 1**) — `22%` of tweets indicated symptoms of depression.
  * **System Output:** `Not found`
  * **Why it failed:** Because our prompt enforces *"If the exact answer is not explicitly stated in the abstracts, reply with ONLY: Not found"*, the LLM refused to equate clinical *"symptoms of depression"* on *"Twitter"* with *"signs of sadness"* on *"microblog posts"*.
* **Example 3B (`Q050` — false `"Not found"` on regional hypernym):**
  * **Question:** *"In European high-school science teaching checks, how did local laptop models compare to cloud models on student error feedback?"*
  * **Gold Source & Reference:** `[2612.29149]` (*MIRA-MINT: German STEM Benchmark, grades 7–10*, retrieved at **Rank 1**) — the best local laptop model matched commercial frontier models on misconception feedback.
  * **System Output:** `Not found`
  * **Why it failed:** The abstract specifies *"German"* and *"grades 7 to 10"* without explicitly printing the words *"European"* or *"high-school"*, triggering over-cautious abstention.
* **Example 3C (`Q033` — partial component extraction instead of headline total):**
  * **Question:** *"In millions of South Asian legal rulings, what share of lines are lawyer arguments or quotes rather than the judge?"*
  * **Gold Source & Reference:** `[2612.26491]` (retrieved at **Rank 1**) — `55.89%` of judicial sentences are not spoken in the deciding court's own voice.
  * **System Output:** *"In Indian court and tribunal judgments, 18.63% of sentences consist of counsel submissions and 12.87% consist of quoted precedents, meaning a significant portion of the text is not spoken in the deciding court's own voice [2612.26491]."*
  * **Why it failed:** The LLM extracted only the two matching sub-categories (`18.63%` + `12.87%`) rather than reporting the abstract's overall `55.89%` non-court figure.

---

### Group 4: Rare Acronym Lexical Miss (2 errors — 8.7%)

Compact dense bi-encoders tokenize unfamiliar newly coined acronyms into generic subword pieces, losing exact lexical specificity where `BM25` excels.

* **Example 4A (`Q001` — unseen acronym `JoDD`):**
  * **Question:** *"Which four frozen backbones were tested with JoDD?"*
  * **Gold Source & Reference:** `[2612.29437]` (*Joint Discrete Diffusion*) — `iLLaDA, Dream, MDLM, and Duo`.
  * **Retrieved Top-3 (Embeddings):** `2612.27098` (Skydive Duo), `2612.29323` (frozen ASR models), `2612.27941` (SEM tutorial).
  * **System Output:** `Embeddings + LLM` → `Not found` (whereas `BM25 + LLM` retrieved `2612.29437` at Rank 1 and answered `iLLaDA, Dream, MDLM, and Duo [2612.29437]`).
* **Example 4B (`Q002` — unseen acronyms `ATOM` and `Volt-B`):**
  * **Question:** *"How many fewer tokens and GFLOPs does ATOM need than Volt-B on ScanNet?"*
  * **Gold Source & Reference:** `[2612.29421]` (*Adaptive TOkens for Masked autoencoders*) — `5.5x fewer tokens and 5.7x fewer GFLOPs`.
  * **Retrieved Top-3 (Embeddings):** `2612.25092` (Tokenizer Choice), `2612.28884` (SieveTok GPU Tokenization), `2612.23871` (Evicted Tokens).
  * **System Output:** `Embeddings + LLM` → `Not found` (whereas `BM25 + LLM` matched `"ATOM"`, `"Volt-B"`, and `"ScanNet"` exactly at Rank 1).

---

## 3. Conclusions & Next Steps (Backed by Empirical Numbers)

1. **Best System and Exact Margin of Victory:**
   * **`Embeddings + LLM (k=3)` is the best overall system**, achieving **77.0% accuracy (`77 / 100`)** on the held-out test set.
   * It outperforms **`Baseline (LLM alone)` (`12 / 100`, `12.0%`) by `+65.0` percentage points** (`6.42×` higher accuracy) because the corpus consists of December 2026 arXiv papers outside the LLM's pretraining knowledge (`6 / 88` or `6.8%` grounded baseline accuracy).
   * It outperforms **`BM25 + LLM (k=3)` (`73 / 100`, `73.0%`) by `+4.0` percentage points** overall, increasing `Retrieval Hit Rate @ 1` by **`+13.6` percentage points** (`62.5%` vs `48.9%`) and `Retrieval Hit Rate @ 3` by **`+5.7` percentage points** (`77.3%` vs `71.6%`).
   * The semantic advantage is largest on plain-language paraphrased queries (`semantic`, `48` items), where `Embeddings + LLM` beats `BM25 + LLM` by **`+16.6` percentage points** (`41 / 48 = 85.4%` vs `33 / 48 = 68.8%`), and on single-paper grounded retrieval (`70` items), where `Hit@3` rises from **`81.4%` (`57 / 70`)** to **`90.0%` (`63 / 70`, `+8.6` pp)**.
   * Strict context-only prompting completely eliminated hallucinations on `unanswerable` traps: both RAG systems achieved **`100.0%` (`12 / 12`)** abstention accuracy, whereas the ungrounded `Baseline` hallucinated false numbers or model names on **`50.0%` (`6 / 12`)** of unanswerable questions.

2. **Primary Bottleneck Diagnosis:**
   * Retrieval accounts for **`87.0%` (`20 / 23`)** of all remaining failures in `Embeddings + LLM`, dominated by the `k = 3` context ceiling on 3–4 paper synthesis queries (**`56.5%`, `13 / 23` errors**), indirect paraphrases (**`21.7%`, `5 / 23`**), and rare acronyms (**`8.7%`, `2 / 23`**). LLM reading accounts for only **`13.0%` (`3 / 23`)** of errors.

3. **What We Would Try Next (Quantified on Our Output):**
   * **Step 1 — Hybrid Retrieval (`BM25 + Embeddings` via Reciprocal Rank Fusion):** `Embeddings + LLM` solved **`14`** questions that `BM25` missed, while `BM25 + LLM` solved **`10`** questions that `Embeddings` missed (including `2 / 2` rare-acronym misses `Q001`–`Q002`, `4 / 5` paraphrase misses, and `3` three-paper queries). In our logged outputs, taking the union of `BM25` top-3 and `Embeddings` top-3 raises grounded retrieval coverage from **`77.3%` (`68 / 88`)** to **`89.8%` (`79 / 88`, `+12.5` pp)**, with an oracle hybrid accuracy ceiling of **`87.0%` (`87 / 100`, `+10.0` pp)**.
   * **Step 2 — Adaptive `top-k` (`k = 6`–`8`) with Cross-Encoder Reranking for Multi-Paper Queries:** Increasing `k` beyond `3` when a query requests multi-study comparison directly addresses **`56.5%` (`13 / 23`)** of errors—specifically the **`10`** four-paper queries (`Q071`–`Q080`) where `k = 3` scored **`0 / 10` (`0.0%`)** despite retrieving `2`–`3` of the `4` required papers.
   * **Step 3 — Domain-Specialized Scientific Embeddings (`SPECTER2/3`) + Two-Step Abstention Verification:** Replacing general-purpose `all-MiniLM-L6-v2` with a scientific-paper embedder targets the **`5`** domain paraphrase misses, while separating fact extraction from `"Not found"` abstention recovers the **`3`** Rank-1 reader errors (`Q019`, `Q033`, `Q050`), pushing single-paper QA accuracy from **`85.7%` (`60 / 70`)** toward **`90.0%` (`63 / 70`)**.
