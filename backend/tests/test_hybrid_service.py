from backend.services.hybrid_service import reciprocal_rank_fusion


def make_vector_results(ids, docs, metas):
    return {"ids": [ids], "documents": [docs], "metadatas": [metas]}


def make_keyword_results(ids, docs, metas):
    return {"ids": ids, "documents": docs, "metadatas": metas}


def test_chunk_found_in_both_lists_ranks_above_single_list_hits():
    # "chunk_a" appears near the top of BOTH the vector and keyword
    # results - it should outrank chunks that only appear in one list,
    # since it accumulates fusion score from both sources.
    vector_results = make_vector_results(
        ["chunk_a", "chunk_b"],
        ["content a", "content b"],
        [{"file": "a.py", "start_line": 1, "end_line": 5}, {"file": "b.py", "start_line": 1, "end_line": 5}]
    )
    keyword_results = make_keyword_results(
        ["chunk_a", "chunk_c"],
        ["content a", "content c"],
        [{"file": "a.py", "start_line": 1, "end_line": 5}, {"file": "c.py", "start_line": 1, "end_line": 5}]
    )

    fused = reciprocal_rank_fusion(vector_results, keyword_results, top_n=3)
    fused_ids = [chunk["id"] for chunk in fused]

    assert fused_ids[0] == "chunk_a"


def test_respects_top_n_limit():
    ids = [f"chunk_{i}" for i in range(10)]
    docs = [f"content {i}" for i in range(10)]
    metas = [{"file": f"{i}.py", "start_line": 1, "end_line": 5} for i in range(10)]

    vector_results = make_vector_results(ids, docs, metas)
    keyword_results = make_keyword_results([], [], [])

    fused = reciprocal_rank_fusion(vector_results, keyword_results, top_n=3)
    assert len(fused) == 3


def test_empty_results_returns_empty_list():
    empty_vector = make_vector_results([], [], [])
    empty_keyword = make_keyword_results([], [], [])

    fused = reciprocal_rank_fusion(empty_vector, empty_keyword, top_n=5)
    assert fused == []
