"""Text chunking heuristics for retrieval pipelines."""


def estimate_tokens(text: str) -> int:
    """Approximate token count (CJK = 1 char/token, else 4 chars/token)."""
    cjk = sum(1 for ch in text if _is_cjk(ch))
    return int(cjk + (len(text) - cjk) / 4.0)


def _is_cjk(ch: str) -> bool:
    o = ord(ch)
    return (
        0x4E00 <= o <= 0x9FFF
        or 0x3040 <= o <= 0x30FF
        or 0xAC00 <= o <= 0xD7AF
    )


def chunk_text(
    text: str,
    chunk_size: int = 400,
    overlap: int = 50,
    separator: str = "\n\n",
) -> list[str]:
    """Split text into overlapping chunks roughly `chunk_size` tokens.

    Splits first on the paragraph separator, then merges paragraphs until
    the chunk approaches `chunk_size` tokens, carrying `overlap` tokens
    into the next chunk for context continuity.
    """
    if overlap >= chunk_size:
        raise ValueError("overlap must be < chunk_size")

    paragraphs = [p for p in text.split(separator) if p.strip()]
    if not paragraphs:
        return []

    chunks, current, current_tokens = [], "", 0
    tail = ""  # carried overlap from previous chunk

    for para in paragraphs:
        piece = (tail + " " + para).strip() if tail else para
        piece_tokens = estimate_tokens(piece)

        if current_tokens + piece_tokens <= chunk_size or not current:
            current = piece
            current_tokens = piece_tokens
        else:
            chunks.append(current)
            # carry the trailing `overlap` tokens forward
            tail = _tail_tokens(current, overlap)
            current = (tail + " " + para).strip()
            current_tokens = estimate_tokens(current)
        tail = ""

    if current:
        chunks.append(current)
    return chunks


def _tail_tokens(text: str, n: int) -> str:
    """Return the last ~n tokens of `text`, capped below the full chunk.

    If the whole chunk is shorter than the requested overlap, returning it
    verbatim would duplicate content in the next chunk, so cap the tail at
    roughly half the chunk to guarantee forward progress and no verbatim
    duplication.
    """
    words = text.split()
    out = []
    acc = 0
    cap = n
    # never return the entire chunk as tail: cap at ~half its token count
    total = estimate_tokens(text)
    if total and cap >= total:
        cap = max(1, total // 2)
    for w in reversed(words):
        acc += estimate_tokens(w)
        out.append(w)
        if acc >= cap:
            break
    return " ".join(reversed(out))
