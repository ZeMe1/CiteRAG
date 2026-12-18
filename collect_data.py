import arxiv
import pandas as pd
from config import DATA_DIR, PAPERS_PATH

TARGET_COUNT = 300


def collect_papers() -> None:
    """Скачивание, очистка и заморозка 300 свежих NLP-абстрактов с arXiv (cs.CL)."""
    if PAPERS_PATH.exists():
        df = pd.read_csv(PAPERS_PATH, dtype={"paper_id": str})
        print(f"База уже заморожена: {PAPERS_PATH} ({len(df)} статей).")
        return

    client = arxiv.Client(page_size=100, delay_seconds=3.0, num_retries=5)
    search = arxiv.Search(
        query="cat:cs.CL",
        max_results=420,
        sort_by=arxiv.SortCriterion.SubmittedDate,
    )

    rows, seen_ids = [], set()
    for result in client.results(search):
        paper_id = result.get_short_id().split("v")[0]
        title = " ".join(result.title.split())
        abstract = " ".join(result.summary.split())
        if paper_id in seen_ids or len(abstract.split()) < 80:
            continue
        seen_ids.add(paper_id)
        rows.append({
            "paper_id": paper_id,
            "title": title,
            "published": result.published.strftime("%Y-%m-%d"),
            "abstract": abstract,
        })
        if len(rows) == TARGET_COUNT:
            break

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(PAPERS_PATH, index=False, encoding="utf-8")
    print(f"Сохранено {len(rows)} статей в {PAPERS_PATH}")


if __name__ == "__main__":
    collect_papers()
