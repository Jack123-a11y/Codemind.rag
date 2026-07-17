from backend.services.file_service import load_repository, read_file_content
from backend.services.chunk_service import chunk_text
import os


def get_language(filename):

    extension = os.path.splitext(filename)[1]

    languages = {
        ".py": "python",
        ".js": "javascript",
        ".java": "java",
        ".cpp": "cpp",
        ".c": "c",
        ".ts": "typescript",
        ".html": "html",
        ".css": "css",
        ".md": "markdown",
        ".json": "json"
    }

    return languages.get(extension, "unknown")


def _chunk_file(relative_path, content, chunk_id_start):
    """
    Shared by both a full repo index and an incremental single-file index,
    so both paths produce chunks in exactly the same shape.
    """
    file_chunks = chunk_text(content, os.path.splitext(relative_path)[1])
    chunks = []
    chunk_id = chunk_id_start

    for index, chunk in enumerate(file_chunks, start=1):
        chunks.append({
            "chunk_id": chunk_id,
            "chunk_index": index,
            "file": relative_path,
            "language": get_language(relative_path),
            "content": chunk["content"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"]
        })
        chunk_id += 1

    return chunks


def index_repository(repo_path):
    """Full index - reads and chunks every file in the repo."""
    repository = load_repository(repo_path)
    chunks = []
    chunk_id = 1

    for file in repository:
        file_chunks = _chunk_file(file["file"], file["content"], chunk_id)
        chunks.extend(file_chunks)
        chunk_id += len(file_chunks)

    return chunks


def index_files(repo_path, relative_paths):
    """
    Incremental index - reads and chunks only the specific files given,
    instead of walking the entire repo. Used when only a handful of files
    changed since the last index, so the other hundreds of unchanged
    files never get re-read or re-embedded.
    """
    chunks = []
    chunk_id = 1

    for relative_path in relative_paths:
        full_path = os.path.join(repo_path, relative_path)

        if not os.path.isfile(full_path):
            continue  # file may have been deleted - caller handles deletions separately

        content = read_file_content(full_path)
        if content is None:
            continue  # unreadable (binary, etc.) - same as full index's behavior

        file_chunks = _chunk_file(relative_path, content, chunk_id)
        chunks.extend(file_chunks)
        chunk_id += len(file_chunks)

    return chunks
