from backend.services.vector_service import collection
from backend.services.doc_service import get_file_chunks, reconstruct_file_content

TEST_FILE_PATTERNS = ["test_", "_test.py", "/tests/", "\\tests\\"]


def find_existing_test_file(repo_name, target_file):
    """
    Looks for a test file already in the repo to use as a style reference -
    generated tests should match the project's actual conventions (pytest
    vs unittest, fixture patterns, naming) rather than generic boilerplate
    the LLM would default to with no example to follow.

    Prefers a test file whose name relates to the target file (e.g.
    target 'app/models.py' -> prefers 'tests/test_models.py' over an
    unrelated test file), falling back to any test file in the repo.
    """
    all_files = collection.get(
        where={"repo_name": repo_name},
        include=["metadatas"]
    )

    unique_files = {meta["file"] for meta in all_files["metadatas"]}
    test_files = [
        f for f in unique_files
        if any(pattern in f.lower() for pattern in TEST_FILE_PATTERNS)
    ]

    if not test_files:
        return None

    target_stem = target_file.split("/")[-1].replace(".py", "").lower()
    related = [f for f in test_files if target_stem in f.lower()]
    chosen = related[0] if related else test_files[0]

    chunks = get_file_chunks(repo_name, chosen)
    return {
        "file": chosen,
        "content": reconstruct_file_content(chunks)
    }
