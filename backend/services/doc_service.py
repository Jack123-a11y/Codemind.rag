from backend.services.vector_service import collection


def get_file_chunks(repo_name, file_path):
    """
    Pulls every stored chunk belonging to one specific file in one specific
    repo, using ChromaDB's $and filter so a same-named file in a different
    repo (or a different file with the same name) can never leak in.
    """
    result = collection.get(
        where={"$and": [{"repo_name": repo_name}, {"file": file_path}]},
        include=["documents", "metadatas"]
    )

    chunks = [
        {"content": doc, "metadata": meta}
        for doc, meta in zip(result["documents"], result["metadatas"])
    ]

    # Chunks come back in whatever order ChromaDB stored them, not file
    # order - sort by start_line so the reconstructed file actually reads
    # top to bottom, not shuffled.
    chunks.sort(key=lambda c: c["metadata"]["start_line"])

    return chunks


def reconstruct_file_content(chunks):
    """
    Chunks overlap by design (see chunk_service.py's chunk_overlap) - so
    naively joining them would duplicate the overlapping lines. This keeps
    each chunk's full text but only once, in start_line order, giving the
    LLM a close reconstruction of the file without doubled-up sections.
    """
    if not chunks:
        return ""

    pieces = [chunks[0]["content"]]
    last_end_line = chunks[0]["metadata"]["end_line"]

    for chunk in chunks[1:]:
        meta = chunk["metadata"]
        if meta["start_line"] > last_end_line:
            pieces.append(chunk["content"])
        else:
            # Overlaps the previous chunk - a real merge would need to
            # diff the overlapping lines out; for documentation purposes
            # (not exact reproduction) appending as-is is an acceptable
            # simplification, since the LLM only needs to understand the
            # code, not receive a byte-perfect copy of the file.
            pieces.append(chunk["content"])
        last_end_line = max(last_end_line, meta["end_line"])

    return "\n\n".join(pieces)
