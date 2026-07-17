from sentence_transformers import CrossEncoder

# Loaded once at import time - the model file (~80MB) downloads on first
# run and is cached locally afterward, so only the very first request
# after starting the server will feel slow.
_model = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank(query, chunks, top_n=5):
    """
    chunks: list of {id, content, metadata, fusion_score} - the output of
    reciprocal_rank_fusion(). Re-scores each one against the query using
    a cross-encoder (query and chunk read together, not compared as two
    separately-computed vectors), then returns only the top_n by that
    more accurate score.
    """
    if len(chunks) == 0:
        return []

    pairs = [(query, chunk["content"]) for chunk in chunks]
    scores = _model.predict(pairs)

    for chunk, score in zip(chunks, scores):
        chunk["rerank_score"] = float(score)

    reranked = sorted(chunks, key=lambda c: c["rerank_score"], reverse=True)

    return reranked[:top_n]
