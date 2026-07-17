import re
from rank_bm25 import BM25Okapi
from backend.services.vector_service import collection

# Keyed by repo_name - each repo gets its own BM25 index, so keyword
# search for "typer" can never surface chunks from "rich" or any other
# previously indexed repo.
_indices = {}


def tokenize(text):
    return re.findall(r"[A-Za-z_][A-Za-z0-9_]*", text.lower())


def build_keyword_index(repo_name):
    """
    Rebuilds the BM25 index for one specific repo, from whatever's
    currently stored in ChromaDB under that repo_name. Call this after
    /index finishes storing that repo's embeddings.
    """
    all_docs = collection.get(
        where={"repo_name": repo_name},
        include=["documents", "metadatas"]
    )

    tokenized_corpus = [tokenize(doc) for doc in all_docs["documents"]]

    _indices[repo_name] = {
        "bm25": BM25Okapi(tokenized_corpus) if tokenized_corpus else None,
        "ids": all_docs["ids"],
        "documents": all_docs["documents"],
        "metadatas": all_docs["metadatas"],
    }


def search_keyword(query, repo_name, top_k=8):
    if repo_name not in _indices:
        build_keyword_index(repo_name)

    index = _indices[repo_name]

    if index["bm25"] is None or len(index["documents"]) == 0:
        return {"ids": [], "documents": [], "metadatas": []}

    scores = index["bm25"].get_scores(tokenize(query))
    ranked_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]

    return {
        "ids": [index["ids"][i] for i in ranked_indices],
        "documents": [index["documents"][i] for i in ranked_indices],
        "metadatas": [index["metadatas"][i] for i in ranked_indices],
    }


def clear_repo_index(repo_name):
    """Drops the cached BM25 index for a repo - used when a repo's
    index is deleted entirely, so a stale in-memory index doesn't keep
    answering keyword searches for data that no longer exists in ChromaDB."""
    _indices.pop(repo_name, None)
