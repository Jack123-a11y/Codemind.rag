from langchain_text_splitters import RecursiveCharacterTextSplitter, Language

LANGUAGE_MAP = {
    ".py": Language.PYTHON,
    ".js": Language.JS,
    ".jsx": Language.JS,
    ".ts": Language.TS,
    ".tsx": Language.TS,
    ".java": Language.JAVA,
    ".cpp": Language.CPP,
    ".c": Language.CPP,
    ".go": Language.GO,
    ".rb": Language.RUBY,
    ".php": Language.PHP,
    ".html": Language.HTML,
    ".md": Language.MARKDOWN,
}


def get_splitter(extension, chunk_size=800, chunk_overlap=100):
    language = LANGUAGE_MAP.get(extension)

    if language:
        return RecursiveCharacterTextSplitter.from_language(
            language=language,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap
        )

    # Fallback for file types with no language-aware splitter
    # (json, yaml, txt, etc.) - plain recursive splitting.
    return RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )


def chunk_text(text, extension=".py"):
    splitter = get_splitter(extension)
    raw_chunks = splitter.split_text(text)

    chunks = []
    search_from = 0

    for chunk in raw_chunks:
        idx = text.find(chunk, search_from)
        if idx == -1:
            # overlap can occasionally place the chunk before search_from;
            # fall back to a full-text search rather than losing the chunk
            idx = text.find(chunk)

        start_line = text.count("\n", 0, idx) + 1
        end_line = start_line + chunk.count("\n")

        chunks.append({
            "content": chunk,
            "start_line": start_line,
            "end_line": end_line
        })

        search_from = idx + 1

    return chunks
