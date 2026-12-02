"""CLI for chunking a text file."""
import argparse
import sys

from .chunker import chunk_text


def main() -> None:
    p = argparse.ArgumentParser(prog="docchunk", description="Chunk text for RAG")
    p.add_argument("--file", "-f", required=True, help="input text file")
    p.add_argument("--size", "-s", type=int, default=400, help="target tokens per chunk")
    p.add_argument("--overlap", "-o", type=int, default=50, help="overlap tokens")
    p.add_argument("--sep", default="\n\n", help="paragraph separator")
    args = p.parse_args()

    try:
        text = open(args.file, encoding="utf-8").read()
    except OSError as e:
        print(f"error: {e}", file=sys.stderr)
        sys.exit(1)

    chunks = chunk_text(text, args.size, args.overlap, args.sep)
    for i, c in enumerate(chunks, 1):
        print(f"--- chunk {i} ---")
        print(c)
        print()


if __name__ == "__main__":
    main()
