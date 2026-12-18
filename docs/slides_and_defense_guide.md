# CiteRAG — Материалы для презентации (10 слайдов) и памятка к защите

Этот документ содержит:
1. **Готовый текст для презентации (ровно 10 слайдов — максимум по условиям PDF)** на английском языке (можно сразу копировать на слайды) + подсказки на русском, что говорить на каждом слайде.
2. **Полную шпаргалку по коду и цифрам** для всех 3 участников команды (*«Expect questions about any number in your notebook and any line of your code»*).

---

## Часть 1. Готовый контент презентации (10 слайдов)

### Slide 1 — Title
* **Title:** CiteRAG: Citation-Grounded Question Answering over arXiv NLP Abstracts
* **Subtitle:** INF 376 Natural Language Processing · Fall 2026 · Track E (RAG)
* **Team:** [Имена 3 участников команды]
* *Что сказать:* Мы построили CiteRAG — RAG-ассистент по научным NLP-статьям с arXiv, который отвечает строго по найденным абстрактам, цитирует ID статьи и отвечает `"Not found"`, если ответа в базе нет.

---

### Slide 2 — Task Formulation
* **Problem:** Standard LLMs hallucinate citations, numbers, and findings when asked about newly published or unfamiliar research papers.
* **Input:** Plain-language question about NLP research (e.g., *"How few tokens are spent refreshing a graph-based academic review with one new article?"*).
* **Output:**
  * 1–2 sentence factual answer grounded **only** in retrieved abstracts + explicit citation `[2612.27329]`;
  * Or `"Not found"` when the requested fact is absent from the collection.
* *Что сказать:* Вход — обычный вопрос пользователя, выход — короткий точный ответ со ссылкой на `paper_id` либо честный отказ `"Not found"` без галлюцинаций.

---

### Slide 3 — Data & Held-Out Test Set
* **Document Collection (`data/papers.csv`):**
  * **300** unique NLP abstracts collected via official `arXiv` API (`cat:cs.CL`).
  * Published **December 15–17, 2026** (84–340 words, median 207 words) — completely unseen during LLM pretraining.
* **Frozen Held-Out Test Set (`data/test_questions.csv` — 100 questions):**
  * `8` Direct factual (explicit model/benchmark acronyms)
  * `48` Semantic paraphrases (plain words, zero rare keywords/numbers from text)
  * `14` Hard topic-cluster & arithmetic synthesis questions
  * `18` Multi-paper comparisons (synthesizing 3–4 papers in the corpus)
  * `12` Unanswerable & metric-substitution traps (`source = NOT_FOUND`)
* *Что сказать:* Мы специально собрали 300 свежих декабрьских статей 2026 года (в 6 раз больше минимума 50), чтобы голая LLM не могла знать ответы наизусть. Тест из 100 вопросов заморозили до настройки системы и прогнали один раз в конце.

---

### Slide 4 — System Architecture (Controlled Comparison)
* **Shared Controlled Settings:** `gemini-3.1-flash-lite`, `temperature = 0.0`, `top_k = 3`, identical grounding prompt for both RAG setups, API key loaded from `Colab Secrets`.
* **Three Setups Compared:**
  1. **Baseline (LLM alone):** Direct question to Gemini without retrieval.
  2. **BM25 + LLM (`k=3`):** Lexical retrieval via `BM25Okapi` over `title + abstract` (alphanumeric lowercase tokens).
  3. **Embeddings + LLM (`k=3`):** Dense semantic retrieval via `all-MiniLM-L6-v2` (384-dim L2-normalized vectors, exact cosine similarity `doc_embeddings @ query_vec`).
* *Что сказать:* Эксперимент полностью честный: у BM25 и Embeddings один и тот же промпт, одна LLM, `temperature=0.0` и `k=3` — отличается только алгоритм поиска.

---

### Slide 5 — Main Results Table (100 Held-Out Questions)

| System | Hit@1 (88) | Hit@3 (88) | Answer Correctness (All 100) | Grounded (88) | Unanswerable (12) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Baseline (LLM alone)** | — | — | **12 / 100 (12.0%)** | 6 / 88 (6.8%) | 6 / 12 (50.0%) |
| **2. BM25 + LLM (`k=3`)** | 43 / 88 (48.9%) | 63 / 88 (71.6%) | **73 / 100 (73.0%)** | 61 / 88 (69.3%) | 12 / 12 (100.0%) |
| **3. Embeddings + LLM (`k=3`)** | **55 / 88 (62.5%)** | **68 / 88 (77.3%)** | **77 / 100 (77.0%)** | **65 / 88 (73.9%)** | **12 / 12 (100.0%)** |

* **Key Gains of `Embeddings + LLM`:** `+65.0 pp` over Baseline (`77%` vs `12%`), `+4.0 pp` overall accuracy and `+13.6 pp` `Hit@1` over `BM25`.
* *Что сказать:* Все ответы проверены вручную. Baseline набрал всего 12% и в половине `NOT_FOUND` вопросов выдумал цифры, тогда как оба RAG дали 100% точность отказа (`12/12`), а `Embeddings + LLM` стал лучшим и по `Hit@1` (62.5%), и по `Hit@3` (77.3%), и по точности ответов (77.0%).

---

### Slide 6 — Where Semantic Embeddings Beat Lexical BM25

| Question Category | Count | Baseline | BM25 + LLM | Embeddings + LLM |
| :--- | :---: | :---: | :---: | :---: |
| `semantic` (plain-language paraphrases) | 48 | 12.5% | 68.8% (33/48) | **85.4% (41/48, +16.6 pp)** |
| `direct` (rare 2026 acronyms: `JoDD`, `ATOM`) | 8 | 0.0% | **100.0% (8/8)** | 75.0% (6/8) |
| `hard_cluster` (competing subtopics) | 14 | 0.0% | **100.0% (14/14)** | 92.9% (13/14) |
| `multi_paper` (3–4 paper synthesis, `k=3`) | 18 | 0.0% | 33.3% (6/18) | 27.8% (5/18) |
| `unanswerable` (missing facts / metric traps) | 12 | 50.0% | **100.0% (12/12)** | **100.0% (12/12)** |

* **Single-paper retrieval (`70` queries):** `Embeddings` reaches **`90.0%` `Hit@3` (`63/70`)** vs **`81.4%` (`57/70`)** for `BM25`.
* *Что сказать:* Когда пользователь спрашивает своими словами без терминов из статьи (`semantic`, 48 вопросов), `Embeddings` громит `BM25` на **+16.6 процентных пункта** (`85.4%` против `68.8%`). А `BM25` чуть сильнее только там, где в вопросе есть редкая новая аббревиатура (`JoDD`, `ATOM`).

---

### Slide 7 — Error Analysis Overview (All 23 Errors of Best System)
* **Total Errors of `Embeddings + LLM`:** **23 / 100** (`87.0%` = `20/23` in Retrieval, `13.0%` = `3/23` in LLM Reading, `0%` Hallucinations).

| Error Group | Stage | Count | Share |
| :--- | :--- | :---: | :---: |
| **1. Multi-paper `top-k` capacity limit (`k=3`)** | Retrieval (`Hit@3 = 0`) | **13** | **56.5%** |
| **2. Semantic / indirect paraphrase miss** | Retrieval (`Hit@3 = 0`) | **5** | **21.7%** |
| **3. LLM over-abstention & partial extraction** | Reader (`Hit@3 = 1`) | **3** | **13.0%** |
| **4. Rare acronym lexical miss** | Retrieval (`Hit@3 = 0`) | **2** | **8.7%** |
| **Total** | | **23** | **100.0%** |

* *Что сказать:* Мы разобрали все 23 ошибки лучшей системы: 20 из 23 (87%) — это промахи этапа поиска, и лишь 3 ошибки (13%) — чтение текста самой LLM.

---

### Slide 8 — Concrete Error Examples (Groups 1–4)
* **Group 1 (`Q073`, Multi-paper `k=3` limit):** Asked to compare **4** clinical studies → retrieved `3/4` gold papers (`2612.29148`, `2612.29127`, `2612.27408`), 4th paper (`2612.27409`) cut off by `k=3` → output `Not found`.
* **Group 2 (`Q053`, Indirect paraphrase):** Asked about *"a Himalayan tongue spoken by thirty million people"* → MiniLM missed `"Nepali"` (`[2612.23864]`) and retrieved multilingual GGUF/Thai ASR papers.
* **Group 3 (`Q019`, LLM over-abstention at Rank 1):** Retrieved gold paper `[2612.29307]` at Rank 1 (`22%` Twitter depression), but strict prompt refused to equate *"Twitter depression"* with *"microblog sadness"* → output `Not found`.
* **Group 4 (`Q001`, Rare acronym):** Unseen acronym `"JoDD"` split into subwords by MiniLM (`Hit@3 = 0`), while `BM25` matched `"JoDD"` at Rank 1 (`iLLaDA, Dream, MDLM, Duo [2612.29437]`).
* *Что сказать:* Коротко показать по 1 живому примеру на каждую из 4 групп ошибок.

---

### Slide 9 — Conclusions & Quantified Next Steps
* **Conclusions:**
  1. `Embeddings + LLM` is best at **`77.0%`** (`+65.0 pp` vs Baseline, `+4.0 pp` vs BM25 overall, `+16.6 pp` on semantic queries).
  2. Strict grounding cut unanswerable hallucinations from **`50.0%` to `0.0%`** (`12/12`).
  3. **`87.0%` (`20/23`)** of remaining failures are retrieval bottlenecks, not LLM generation errors.
* **What We Would Try Next (Backed by Logged Numbers):**
  1. **Hybrid Search (`BM25 + Embeddings` RRF):** `Embeddings` solved `14` items `BM25` missed; `BM25` solved `10` items `Embeddings` missed. Union of both top-3 pools lifts retrieval coverage from **`77.3%` (`68/88`) to `89.8%` (`79/88`, `+12.5 pp`)** (oracle accuracy ceiling: **`87/100`**).
  2. **Adaptive `top-k` (`k=6..8`) + Cross-Encoder Reranker:** Targets the **`13/23` (`56.5%`)** multi-paper errors (`0/10` on 4-paper queries under `k=3`).
  3. **Two-Step Abstention Check + Scientific Embedder (`SPECTER3`):** Targets the **`3`** Rank-1 over-abstentions and **`5`** domain paraphrase misses.

---

### Slide 10 — Live Demo
* **Interactive Notebook Cell (`CiteRAG_Final.ipynb` → Section 6):**
  * Input any natural-language question on our 300 arXiv NLP abstracts.
  * Inspect **Baseline (LLM alone)** vs **Top-3 Retrieved Papers (`paper_id`, cosine score, title)** and **CiteRAG Grounded Answer**.
* **Ready for 2–3 live test inputs from the instructor!**

---

## Часть 2. Шпаргалка для команды к защите (Код + Цифры + Вопросы тичера)

### 1. Объяснение каждой ключевой строчки кода (если спросят по ноутбуку)

* **`get_api_key()`:** сначала вызывает `google.colab.userdata.get("GEMINI_API_KEY")`, чтобы ключ читался безопасно из `Colab Secrets` и никогда не светился в коде ноутбука; если запущено локально в PyCharm — читает `.env` через `load_dotenv()`.
* **`tokenize(text)`:** `re.findall(r"[a-z0-9]+", text.lower())` — переводит текст в нижний регистр и оставляет только слова и цифры без знаков препинания. Нужно для `BM25Okapi`, чтобы `"JoDD,"` и `"jodd"` считались одним словом.
* **`BM25Okapi`:** классическая формула лексического поиска (улучшенный TF-IDF с насыщением частоты слова и нормировкой на длину абстракта). Ищет по точному совпадению слов.
* **`SentenceTransformer("all-MiniLM-L6-v2")` + `normalize_embeddings=True`:** нейросеть превращает каждый абстракт в вектор из `384` чисел (`doc_embeddings` имеет размер `(300, 384)`). Флаг `normalize_embeddings=True` делает длину каждого вектора равной `1`.
* **Почему косинусная близость записана в одну строчку `scores = doc_embeddings @ query_vec`?**
  Формула косинуса: $\cos(a, b) = \frac{a \cdot b}{\|a\|\|b\|}$. Так как оба вектора уже нормированы ($\|a\| = 1$ и $\|b\| = 1$), знаменатель равен `1`, и матричное умножение `@` дает **точное косинусное сходство** за миллисекунду без лишних библиотек!
* **`scores.argsort()[-k:][::-1]`:** `argsort()` сортирует индексы статей по возрастанию скора, `[-k:]` берет последние `3` (самые большие), а `[::-1]` разворачивает их по убыванию (Rank 1, Rank 2, Rank 3).
* **`temperature=0.0` в `call_llm`:** отключает случайность генерации LLM (модель всегда выбирает самый вероятный ответ), чтобы результаты эксперимента были воспроизводимыми.

---

### 2. Топ-6 вопросов, которые может задать преподаватель, и готовые ответы

1. **«Почему у Baseline всего 12% точности?»**
   Потому что все 300 статей в нашей базе вышли **15–17 декабря 2026 года** — после обучения модели. На 88 вопросах по статьям голая LLM смогла ответить общими знаниями только на `6/88` (`6.8%`), а на `12` вопросах `NOT_FOUND` правильно промолчала только в `6/12` случаях (в остальных `6` выдумала несуществующие числа и модели).
2. **«Как именно считался `Hit Rate @ 3` на вопросах `multi_paper` и `NOT_FOUND`?»**
   `Hit Rate @ 3` считается только по **88 вопросам, у которых есть документ-источник в базе** (`source_paper_id != NOT_FOUND`). Попадание засчитывается (`1`), если **все** нужные для ответа статьи вошли в топ-3 (`req.issubset(set(retrieved_ids))`). Для `12` вопросов `NOT_FOUND` целевого документа не существует, поэтому они оцениваются по `Answer Correctness` (ответила ли система `"Not found"`).
3. **«Разница между `Embeddings + LLM` (77%) и `BM25 + LLM` (73%) — всего 4 вопроса из 100. Почему вы считаете Embeddings лучше?»**
   Отличный вопрос! На всем сете разница `+4.0 п.п.`, потому что сет включает `18` мульти-статейных вопросов (где оба упираются в потолок `k=3`) и `8` вопросов с точными акронимами. Но на главной целевой группе — **48 разговорных перефразированных вопросах (`semantic`)** — `Embeddings` выигрывает **`41/48 (85.4%)` против `33/48 (68.8%)` (+16.6 п.п.)**, а по точности первого документа `Hit@1` — **`62.5%` против `48.9%` (+13.6 п.п.)**. При этом у обоих методов дополняющие сильные стороны — поэтому наш первый Next Step это гибрид `BM25 + Embeddings` (`89.8%` покрытия).
4. **«Почему не разбивали документы на мелкие чанки (chunking)?»**
   Наши документы — это абстракты arXiv длиной от `84` до `340` слов (медиана `207` слов). Это уже идеальный размер одного смыслового чанка (~260 токенов), который целиком помещается в окно `all-MiniLM-L6-v2` (256 wordpieces). Резать один абстракт пополам вредно — оторвется название метода в первом предложении от цифр результата в последнем.
5. **«Как вы гарантировали отсутствие утечки тест-сета (data leakage)?»**
   `test_questions.csv` был заморожен до настройки промпта, отладка кода велась только на 4 отдельных черновых вопросах по зарезервированным статьям (`2612.23508`, `2612.23488`, `2612.23471`), которые не входят в тест-сет, и никаких гиперпараметров на тесте мы не подбирали (`k=3`, `temperature=0.0`).
6. **«Что будет, если на демо я спрошу вопрос, которого вообще нет в ваших 300 статьях?»**
   Ретривер всё равно принесет 3 самых близких по теме абстракта, но благодаря жесткому правилу в промпте (*отвечай ТОЛЬКО если точный факт явно написан в абстрактах, иначе выведи `Not found`*) LLM проверит эти 3 текста, не найдет ответа и вернет `Not found` (на нашем тесте точность отказа составила `12/12 = 100%`).
