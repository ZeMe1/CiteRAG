from rag import ask_embeddings


def main() -> None:
    """Интерактивный терминальный запуск CiteRAG (Embeddings + LLM)."""
    print("=== CiteRAG: Research Paper Assistant (type 'q' to quit) ===")
    while True:
        question = input("\nEnter question (or 'q' to quit): ").strip()
        if not question or question.lower() == "q":
            break
        answer, docs = ask_embeddings(question)
        print("\nTop-3 retrieved papers:")
        for row in docs.itertuples():
            print(f"  [{row.paper_id}] (score={row.score:.3f}) {row.title}")
        print(f"\nAnswer: {answer}")


if __name__ == "__main__":
    main()
