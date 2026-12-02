# doc-chunker

A dependency-free text chunking CLI for RAG pipelines. Split documents into
overlapping, token-aware chunks — no heavyweight NLP deps required.

## Features

- **Token-aware** chunk sizing (CJK counted 1 char ≈ 1 token, else 4 chars ≈ 1 token)
- **Overlapping** chunks so context isn't lost at boundaries
- **Paragraph-first** splitting, then merged up to the target size
- **Zero dependencies** — Python standard library only

## Install

```bash
pip install -e .
```

## Usage

```bash
# chunk a file
docchunk -f document.txt

# tune size and overlap
docchunk -f document.txt -s 400 -o 50

# custom paragraph separator
docchunk -f document.txt --sep '\n\n'
```

Library usage:

```python
from doc_chunker.chunker import chunk_text

chunks = chunk_text(long_text, chunk_size=400, overlap=50)
for c in chunks:
    print(len(c))
```

## Layout

```
doc_chunker/
  __init__.py   # version
  chunker.py    # chunk_text / estimate_tokens
  cli.py        # docchunk command-line interface
tests/
  test_chunker.py
```

## How chunking works

1. Split on the paragraph separator (default `\n\n`).
2. Merge paragraphs into a chunk until it approaches `chunk_size` tokens.
3. Carry the trailing `overlap` tokens of each chunk into the next, so
   context spans the boundary.

## Limitations

Token counts are approximations (see the tokenizer heuristic above). For
exact tokenization, plug in a real tokenizer as a dependency — the interface
stays the same.

## License

MIT