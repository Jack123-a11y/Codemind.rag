import chromadb

# Create Chroma client
client = chromadb.PersistentClient(path="data/chroma_db")

# Create or get collection
collection = client.get_or_create_collection(
    name="github_repository"
)

def store_embedding(id, text, embedding, metadata):

    collection.add(
        ids=[id],
        documents=[text],
        embeddings=[embedding],
        metadatas=[metadata]
    )

def store_embeddings_batch(ids, texts, embeddings, metadatas, batch_size=500):
    """
    One collection.add() call per batch instead of one per chunk.
    batch_size caps each call - ChromaDB can technically take everything
    at once, but chunking into groups of 500 keeps memory/payload size
    predictable on very large repos rather than building one giant call.
    """
    for i in range(0, len(ids), batch_size):
        collection.add(
            ids=ids[i:i + batch_size],
            documents=texts[i:i + batch_size],
            embeddings=embeddings[i:i + batch_size],
            metadatas=metadatas[i:i + batch_size]
        )

def get_collection_count():

    return collection.count()

def delete_file_chunks(repo_name, file_path):
    """
    Removes every existing chunk for one specific file in one specific repo.
    Used during incremental re-indexing: before re-embedding a modified
    file (or removing a deleted one), its old chunks need to be cleared
    out first, or stale + fresh chunks for the same file would both exist
    side by side, corrupting retrieval with outdated content.
    """
    collection.delete(
        where={"$and": [{"repo_name": repo_name}, {"file": file_path}]}
    )

def delete_repo_chunks(repo_name):
    """Removes every chunk belonging to one repo - used when a user
    deletes a repo's index entirely, not just one changed file."""
    collection.delete(where={"repo_name": repo_name})

def search_similar_chunks(query_embedding, top_k=8, repo_name=None):
    """
    repo_name scopes the search to only chunks belonging to that repo.
    Without this, every question searches every repo you've ever indexed,
    all mixed together in one collection.
    """
    where_filter = {"repo_name": repo_name} if repo_name else None

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        where=where_filter
    )

    return results


def get_repo_stats(repo_name):
    """
    Recomputes the same summary /index normally returns (file count,
    chunk count, language breakdown), but reads it straight from what's
    already stored in ChromaDB - no embedding calls, no LLM calls, no
    re-reading files off disk. Cheap enough to call every time someone
    picks an already-indexed repo, instead of re-running the whole
    indexing pipeline just to show numbers that haven't changed.
    """
    result = collection.get(
        where={"repo_name": repo_name},
        include=["metadatas"]
    )

    if len(result["metadatas"]) == 0:
        return None

    file_languages = {}
    for meta in result["metadatas"]:
        file_languages[meta["file"]] = meta.get("language", "unknown")

    language_counts = {}
    for lang in file_languages.values():
        language_counts[lang] = language_counts.get(lang, 0) + 1

    total_files = len(file_languages)
    languages = sorted(
        [
            {"language": lang, "percentage": round(count / total_files * 100)}
            for lang, count in language_counts.items()
        ],
        key=lambda item: item["percentage"],
        reverse=True
    )

    return {
        "total_files": total_files,
        "total_chunks": len(result["metadatas"]),
        "languages": languages
    }


def get_repo_files(repo_name):
    """
    Returns every unique file indexed for this repo, with its language -
    used for a file browser sidebar. Cheap: reads existing metadata,
    no embedding/LLM calls, same pattern as get_repo_stats().
    """
    result = collection.get(
        where={"repo_name": repo_name},
        include=["metadatas"]
    )

    files = {}
    for meta in result["metadatas"]:
        files[meta["file"]] = meta.get("language", "unknown")

    return sorted(
        [{"file": f, "language": lang} for f, lang in files.items()],
        key=lambda item: item["file"]
    )
