import time
import pandas as pd
from config import GRADED_PATH, PREDICTIONS_PATH, QUESTIONS_PATH, RESULTS_DIR


def run_predictions() -> None:
    """Единственный прогон замороженного test_questions.csv по всем 3 системам."""
    from rag import ask_baseline, ask_bm25, ask_embeddings
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    questions = pd.read_csv(QUESTIONS_PATH, dtype=str)
    rows = pd.read_csv(PREDICTIONS_PATH, dtype=str).to_dict("records") if PREDICTIONS_PATH.exists() else []
    done_ids = {r["question_id"] for r in rows}

    for idx, q in enumerate(questions.itertuples(), start=1):
        if q.question_id in done_ids:
            continue
        base_ans = ask_baseline(q.question)
        time.sleep(4.1)
        bm25_ans, bm25_docs = ask_bm25(q.question)
        time.sleep(4.1)
        emb_ans, emb_docs = ask_embeddings(q.question)
        time.sleep(4.1)

        bm25_ids = bm25_docs["paper_id"].tolist()
        emb_ids = emb_docs["paper_id"].tolist()
        grounded = q.source_paper_id != "NOT_FOUND"
        req = set(q.source_paper_id.split(";")) if grounded else set()

        rows.append({
            "question_id": q.question_id,
            "question_type": q.question_type,
            "question": q.question,
            "reference_answer": q.reference_answer,
            "source_paper_id": q.source_paper_id,
            "baseline_answer": base_ans,
            "bm25_retrieved_ids": ";".join(bm25_ids),
            "bm25_hit_at_1": int(req.issubset({bm25_ids[0]})) if grounded else "",
            "bm25_hit_at_3": int(req.issubset(set(bm25_ids))) if grounded else "",
            "bm25_answer": bm25_ans,
            "emb_retrieved_ids": ";".join(emb_ids),
            "emb_hit_at_1": int(req.issubset({emb_ids[0]})) if grounded else "",
            "emb_hit_at_3": int(req.issubset(set(emb_ids))) if grounded else "",
            "emb_answer": emb_ans,
        })
        pd.DataFrame(rows).to_csv(PREDICTIONS_PATH, index=False, encoding="utf-8")
        print(f"[{idx}/{len(questions)}] {q.question_id} saved")


def print_results_table() -> None:
    """Вывод итоговой сводной таблицы метрик по проверенному graded_predictions.csv."""
    df = pd.read_csv(GRADED_PATH)
    g = df[df["source_paper_id"] != "NOT_FOUND"]
    u = df[df["source_paper_id"] == "NOT_FOUND"]
    n_all, n_g, n_u = len(df), len(g), len(u)
    summary = pd.DataFrame([
        {
            "System": "1. Baseline (LLM alone)",
            f"Hit@1 ({n_g})": "—",
            f"Hit@3 ({n_g})": "—",
            f"Correct (All {n_all})": f"{df['baseline_correct'].sum()}/{n_all} ({df['baseline_correct'].mean()*100:.1f}%)",
            f"Grounded ({n_g})": f"{g['baseline_correct'].sum()}/{n_g}",
            f"NotFound ({n_u})": f"{u['baseline_correct'].sum()}/{n_u}",
        },
        {
            "System": "2. BM25 + LLM (k=3)",
            f"Hit@1 ({n_g})": f"{int(g['bm25_hit_at_1'].sum())}/{n_g} ({g['bm25_hit_at_1'].mean()*100:.1f}%)",
            f"Hit@3 ({n_g})": f"{int(g['bm25_hit_at_3'].sum())}/{n_g} ({g['bm25_hit_at_3'].mean()*100:.1f}%)",
            f"Correct (All {n_all})": f"{df['bm25_correct'].sum()}/{n_all} ({df['bm25_correct'].mean()*100:.1f}%)",
            f"Grounded ({n_g})": f"{g['bm25_correct'].sum()}/{n_g}",
            f"NotFound ({n_u})": f"{u['bm25_correct'].sum()}/{n_u}",
        },
        {
            "System": "3. Embeddings + LLM (k=3)",
            f"Hit@1 ({n_g})": f"{int(g['emb_hit_at_1'].sum())}/{n_g} ({g['emb_hit_at_1'].mean()*100:.1f}%)",
            f"Hit@3 ({n_g})": f"{int(g['emb_hit_at_3'].sum())}/{n_g} ({g['emb_hit_at_3'].mean()*100:.1f}%)",
            f"Correct (All {n_all})": f"{df['emb_correct'].sum()}/{n_all} ({df['emb_correct'].mean()*100:.1f}%)",
            f"Grounded ({n_g})": f"{g['emb_correct'].sum()}/{n_g}",
            f"NotFound ({n_u})": f"{u['emb_correct'].sum()}/{n_u}",
        },
    ])
    print(summary.to_string(index=False))
    errors = df[df["emb_correct"] == 0]
    err_table = (
        errors["emb_error_group"]
        .value_counts()
        .rename_axis("Error Group (Embeddings + LLM)")
        .reset_index(name="Count")
    )
    err_table["Share"] = (err_table["Count"] / len(errors) * 100).map(lambda x: f"{x:.1f}%")
    print(f"\nError Analysis Summary ({len(errors)} total errors):")
    print(err_table.to_string(index=False))


if __name__ == "__main__":
    if GRADED_PATH.exists():
        print_results_table()
    else:
        run_predictions()
