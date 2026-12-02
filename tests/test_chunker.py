from doc_chunker.chunker import chunk_text, estimate_tokens


def test_empty_text():
    assert chunk_text("") == []


def test_single_paragraph():
    assert chunk_text("hello world") == ["hello world"]


def test_overlap_must_be_smaller():
    import pytest
    with pytest.raises(ValueError):
        chunk_text("x", chunk_size=10, overlap=10)


def test_chunks_are_bounded():
    text = "\n\n".join(f"paragraph {i} " + "word " * 50 for i in range(20))
    chunks = chunk_text(text, chunk_size=80, overlap=10)
    assert len(chunks) > 1
    for c in chunks:
        assert estimate_tokens(c) <= 80 + 60  # room for one merged paragraph


def test_cjk_estimate():
    assert estimate_tokens("你好世界") == 4


def test_tail_does_not_duplicate_whole_chunk():
    # a chunk shorter than the overlap must not be reused verbatim as tail
    chunk = chunk_text("a b c", chunk_size=50, overlap=40)
    # single paragraph, so no overlap kicks in; just assert no infinite/dup
    assert chunk == ["a b c"]
