import argparse

from .pipeline import WebsiteQASystem


def main() -> None:
    parser = argparse.ArgumentParser(description="Website question answering demo")
    parser.add_argument("--url", action="append", default=[], help="Website URL to ingest")
    parser.add_argument("--html", action="append", default=[], help="Local HTML file to ingest")
    parser.add_argument("--question", required=True, help="Question to ask")
    parser.add_argument("--top-k", type=int, default=5, help="Number of chunks to retrieve")
    parser.add_argument(
        "--crawl",
        action="store_true",
        help="Crawl internal pages from the first URL before answering",
    )
    parser.add_argument("--max-pages", type=int, default=8, help="Maximum pages to crawl")
    args = parser.parse_args()

    qa = WebsiteQASystem()
    if args.crawl:
        if not args.url:
            raise SystemExit("--crawl requires at least one --url.")
        qa.crawl_website(args.url[0], question=args.question, max_pages=args.max_pages)
    else:
        for path in args.html:
            qa.ingest_file(path)
        for url in args.url:
            qa.ingest_url(url)

    if not qa.documents:
        raise SystemExit("Please provide at least one --url or --html input.")

    result = qa.ask(args.question, top_k=args.top_k)
    print(f"Question: {result.question}")
    print(f"Answer: {result.answer}")
    print(f"Confidence: {result.confidence}")
    print("Sources:")
    for source in result.sources:
        print(f"- {source.chunk.source_url} | score={source.score:.3f}")


if __name__ == "__main__":
    main()
