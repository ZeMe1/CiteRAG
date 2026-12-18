import re
import time
import numpy as np
import pandas as pd
from google import genai
from google.genai import types
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from config import EMBED_MODEL, LLM_MODEL, PAPERS_PATH, TOP_K, get_api_key

papers_df = pd.read_csv(PAPERS_PATH, dtype={"paper_id": str})
corpus_texts = (papers_df["title"] + ". " + papers_df["abstract"]).tolist()


def tokenize(text: str) -> list[str]:
    """Разбиение текста на токены в нижнем регистре без пунктуации."""
    return re.findall(r"[a-z0-9]+", text.lower())


bm25_index = BM25Okapi([tokenize(t) for t in corpus_texts])
embedder = SentenceTransformer(EMBED_MODEL)
doc_embeddings = embedder.encode(corpus_texts, normalize_embeddings=True, show_progress_bar=False)
_client = None


def retrieve_bm25(query: str, k: int = TOP_K) -> pd.DataFrame:
    """Лексический поиск топ-k статей по алгоритму BM25."""
    scores = np.asarray(bm25_index.get_scores(tokenize(query)))
    top_idx = scores.argsort()[-k:][::-1]
    return papers_df.iloc[top_idx].assign(score=scores[top_idx])


def retrieve_embeddings(query: str, k: int = TOP_K) -> pd.DataFrame:
    """Семантический поиск топ-k статей по косинусной близости эмбеддингов."""
    query_vec = embedder.encode(query, normalize_embeddings=True, show_progress_bar=False)
    scores = doc_embeddings @ query_vec
    top_idx = scores.argsort()[-k:][::-1]
    return papers_df.iloc[top_idx].assign(score=scores[top_idx])


def call_llm(prompt: str) -> str:
    """Детерминированный запрос к Gemini (temperature=0.0) с повтором при коде 429."""
    global _client
    if _client is None:
        _client = genai.Client(api_key=get_api_key())
    for attempt in range(4):
        try:
            resp = _client.models.generate_content(
                model=LLM_MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.0),
            )
            return (resp.text or "Not found").strip()
        except Exception as err:
            if attempt == 3 or ("429" not in str(err) and "503" not in str(err)):
                raise
            time.sleep(20 * (attempt + 1))
    return "Not found"


def ask_baseline(question: str) -> str:
    """Версия 1 (Baseline): ответ голой LLM без поиска по базе статей."""
    prompt = (
        "Answer the following question about NLP research papers concisely in 1-2 sentences. "
        "If you do not know the exact factual answer, reply with exactly: Not found\n\n"
        f"Question: {question}"
    )
    return call_llm(prompt)


def _answer_from_docs(question: str, docs: pd.DataFrame) -> tuple[str, pd.DataFrame]:
    """Генерация ответа строго по найденным абстрактам с цитированием [paper_id]."""
    context = "\n\n".join(
        f"[{r.paper_id}] Title: {r.title}\nAbstract: {r.abstract}" for r in docs.itertuples()
    )
    prompt = (
        "You are a research paper assistant. Answer the question in 1-2 sentences using ONLY "
        "the provided arXiv abstracts, and cite the source paper ID in brackets like [2612.12345]. "
        "If the exact answer is not explicitly stated in the abstracts, reply with ONLY: Not found\n\n"
        f"Abstracts:\n{context}\n\nQuestion: {question}"
    )
    return call_llm(prompt), docs


def ask_bm25(question: str, k: int = TOP_K) -> tuple[str, pd.DataFrame]:
    """Версия 2 (BM25 + LLM): лексический поиск топ-k статей и ответ LLM."""
    return _answer_from_docs(question, retrieve_bm25(question, k))


def ask_embeddings(question: str, k: int = TOP_K) -> tuple[str, pd.DataFrame]:
    """Версия 3 (Embeddings + LLM): семантический поиск топ-k статей и ответ LLM."""
    return _answer_from_docs(question, retrieve_embeddings(question, k))
