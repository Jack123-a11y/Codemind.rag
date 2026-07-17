def reciprocal_rank_fusion(vector_results, keyword_results, k=60, top_n=8):
    """
    Combines two independently-ranked result sets into one ranking.

    Why RRF instead of averaging raw scores: vector distances and BM25
    scores live on completely different, incomparable scales. RRF sidesteps
    that by only looking at *rank position* (1st, 2nd, 3rd...) in each list,
    not the raw score value - so nothing needs to be normalized.

    Each chunk earns 1/(k + rank) points from each list it appears in.
    A chunk ranked highly in both lists accumulates points from both,
    naturally floating to the top of the merged ranking. k=60 is the
    standard constant from the original RRF paper - it just softens how
    much rank 1 dominates over rank 2, 3, etc.
    """
    scores = {}
    info = {}

    for rank, doc_id in enumerate(vector_results["ids"][0]):
        scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + rank)
        info[doc_id] = {
            "content": vector_results["documents"][0][rank],
            "metadata": vector_results["metadatas"][0][rank],
        }

    for rank, doc_id in enumerate(keyword_results["ids"]):
        scores[doc_id] = scores.get(doc_id, 0) + 1 / (k + rank)
        if doc_id not in info:
            info[doc_id] = {
                "content": keyword_results["documents"][rank],
                "metadata": keyword_results["metadatas"][rank],
            }

    ranked_ids = sorted(scores.keys(), key=lambda doc_id: scores[doc_id], reverse=True)

    return [
        {
            "id": doc_id,
            "content": info[doc_id]["content"],
            "metadata": info[doc_id]["metadata"],
            "fusion_score": scores[doc_id],
        }
        for doc_id in ranked_ids[:top_n]
    ]
