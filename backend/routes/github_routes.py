from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models.user_model import User
from backend.services.auth_dependency import get_current_user
from backend.models.user_repo_model import UserRepo
from backend.services.user_repo_service import record_user_repo, get_user_repos

from backend.services.vector_service import store_embedding, store_embeddings_batch, delete_file_chunks, delete_repo_chunks, get_repo_stats, get_repo_files
from backend.models.request_models import RepoRequest
from backend.services.github_service import clone_repository, get_current_commit, pull_latest_changes, get_changed_files
from backend.services.vector_service import get_collection_count
from backend.models.request_models import IndexRequest
from backend.models.request_models import SearchRequest
from backend.services.vector_service import search_similar_chunks
from backend.services.index_service import index_repository, index_files
from backend.models.request_models import EmbedRequest
from backend.services.embedding_service import create_embedding, create_embeddings_batch
from backend.services.llm_service import ask_gemini, ask_repository, generate_documentation, generate_tests, explain_bug
from backend.services.keyword_service import search_keyword, build_keyword_index, clear_repo_index
from backend.services.hybrid_service import reciprocal_rank_fusion
from backend.services.rerank_service import rerank
from backend.services.graph_service import build_import_graph, graph_to_dict, graph_to_mermaid, summarize_graph_as_text
from backend.services.doc_service import get_file_chunks, reconstruct_file_content
from backend.services.test_service import find_existing_test_file
from backend.services.index_state_service import get_last_commit, save_last_commit, clear_last_commit
from backend.services.cache_service import make_cache_key, get_cached, set_cached_for_repo, invalidate_repo
from backend.models.request_models import DocRequest, TestRequest, BugRequest
import os
import time
import shutil

ARCHITECTURE_KEYWORDS = [
    "architecture", "structure", "depend", "dependency", "dependencies",
    "organized", "organised", "overview", "how are files", "how is this project",
    "module", "modules", "layout"
]

def is_architecture_question(question):
    lowered = question.lower()
    return any(keyword in lowered for keyword in ARCHITECTURE_KEYWORDS)

router = APIRouter()


@router.get("/repos/{repo_name}/files")
def repo_files(repo_name: str, current_user: User = Depends(get_current_user)):
    files = get_repo_files(repo_name)
    return {"files": files}

@router.get("/repos/{repo_name}/status")
def repo_status(repo_name: str, current_user: User = Depends(get_current_user)):
    stats = get_repo_stats(repo_name)

    if stats is None:
        return {"indexed": False}

    return {
        "indexed": True,
        "total_files": stats["total_files"],
        "total_chunks": stats["total_chunks"],
        "vectors_in_db": get_collection_count(),
        "languages": stats["languages"]
    }

@router.get("/my-repos")
def my_repos(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    repos = get_user_repos(db, current_user.id)
    return {
        "repos": [
            {"repo_name": r.repo_name, "repo_url": r.repo_url, "last_accessed": r.last_accessed}
            for r in repos
        ]
    }


@router.delete("/repos/{repo_name}")
def delete_repo(
    repo_name: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo_path = os.path.join("data", "repos", repo_name)

    delete_repo_chunks(repo_name)
    clear_repo_index(repo_name)
    clear_last_commit(repo_name)
    invalidate_repo(repo_name)

    if os.path.isdir(repo_path):
        shutil.rmtree(repo_path)

    # Only remove THIS user's history entry - the underlying repo data is
    # shared, but if another user still has it in their own recent list,
    # deleting it here (for you) shouldn't touch their history. In
    # practice the repo itself is gone now for everyone (files + vectors
    # deleted above), so their entry would just 404 if they tried to use
    # it - a known simplification, noted rather than hidden.
    db.query(UserRepo).filter(
        UserRepo.user_id == current_user.id,
        UserRepo.repo_name == repo_name
    ).delete()
    db.commit()

    return {
        "message": f"Deleted all indexed data and cloned files for '{repo_name}'.",
        "repository": repo_name
    }

@router.post("/clone")
def clone_repo(
    request: RepoRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    try:
        cloned, location = clone_repository(request.repo_url, request.github_token)
    except (RuntimeError, ValueError) as e:
        # The error message from clone_repository() has already had any
        # token stripped out of it before it ever reaches here - safe to
        # pass straight through to the API response.
        raise HTTPException(status_code=400, detail=str(e))

    if cloned:
        message = "Repository cloned successfully!"
    else:
        message = "Repository already exists!"

    repo_name = os.path.basename(location)
    # Store the clean URL the user gave us, never one with a token
    # embedded in it - request.repo_url, not any token-modified version.
    record_user_repo(db, current_user.id, repo_name, request.repo_url)

    return {
        "message": message,
        "location": location
    }

@router.post("/index")
def index_repo(request: IndexRequest, current_user: User = Depends(get_current_user)):
    repo_path = os.path.join("data", "repos", request.repo_name)

    if not os.path.isdir(repo_path):
        raise HTTPException(
            status_code=404,
            detail=f"No folder found at '{os.path.abspath(repo_path)}'. Did /clone save it somewhere else?"
        )

    t0 = time.time()
    chunks = index_repository(repo_path)
    t1 = time.time()
    print(f"[timing] read + chunk: {t1 - t0:.2f}s ({len(chunks)} chunks)")

    if len(chunks) == 0:
        raise HTTPException(
            status_code=422,
            detail=f"Folder '{repo_path}' exists but no readable files were found inside it."
        )

    texts = [chunk["content"] for chunk in chunks]
    embeddings = create_embeddings_batch(texts)
    t2 = time.time()
    print(f"[timing] embed: {t2 - t1:.2f}s")

    ids = [f"{request.repo_name}::{chunk['file']}::{chunk['chunk_index']}" for chunk in chunks]
    metadatas = [
        {
            "repo_name": request.repo_name,
            "file": chunk["file"],
            "start_line": chunk["start_line"],
            "end_line": chunk["end_line"],
            "language": chunk["language"]
        }
        for chunk in chunks
    ]

    store_embeddings_batch(ids, texts, embeddings, metadatas)
    t3 = time.time()
    print(f"[timing] store in chromadb: {t3 - t2:.2f}s")

    build_keyword_index(request.repo_name)
    t4 = time.time()
    print(f"[timing] rebuild bm25 index: {t4 - t3:.2f}s")
    print(f"[timing] TOTAL: {t4 - t0:.2f}s")

    file_languages = {}
    for chunk in chunks:
        file_languages[chunk["file"]] = chunk["language"]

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

    save_last_commit(request.repo_name, get_current_commit(repo_path))
    invalidate_repo(request.repo_name)

    return {
        "message": "Repository indexed successfully",
        "repository": request.repo_name,
        "total_files": total_files,
        "total_chunks": len(chunks),
        "vectors_in_db": get_collection_count(),
        "languages": languages
    }

@router.post("/reindex")
def reindex_repo(request: IndexRequest, current_user: User = Depends(get_current_user)):
    repo_path = os.path.join("data", "repos", request.repo_name)

    if not os.path.isdir(repo_path):
        raise HTTPException(
            status_code=404,
            detail=f"No folder found at '{os.path.abspath(repo_path)}'."
        )

    last_commit = get_last_commit(request.repo_name)

    if last_commit is None:
        raise HTTPException(
            status_code=400,
            detail="This repo has never been indexed with /index yet. "
                   "Run /index first, then /reindex can do incremental updates after that."
        )

    old_commit, new_commit = pull_latest_changes(repo_path)

    if old_commit == new_commit:
        return {
            "message": "Already up to date - no new commits since last index.",
            "repository": request.repo_name,
            "files_changed": 0
        }

    changed = get_changed_files(repo_path, old_commit, new_commit)

    if len(changed) == 0:
        save_last_commit(request.repo_name, new_commit)
        return {
            "message": "Pulled new commits, but no tracked files changed.",
            "repository": request.repo_name,
            "files_changed": 0
        }

    files_to_reindex = []
    files_deleted = []

    for status, file_path in changed:
        delete_file_chunks(request.repo_name, file_path)

        if status == "D":
            files_deleted.append(file_path)
        else:
            files_to_reindex.append(file_path)

    new_chunks = index_files(repo_path, files_to_reindex)

    if len(new_chunks) > 0:
        texts = [chunk["content"] for chunk in new_chunks]
        embeddings = create_embeddings_batch(texts)

        ids = [f"{request.repo_name}::{chunk['file']}::{chunk['chunk_index']}" for chunk in new_chunks]
        metadatas = [
            {
                "repo_name": request.repo_name,
                "file": chunk["file"],
                "start_line": chunk["start_line"],
                "end_line": chunk["end_line"],
                "language": chunk["language"]
            }
            for chunk in new_chunks
        ]

        store_embeddings_batch(ids, texts, embeddings, metadatas)

    build_keyword_index(request.repo_name)
    save_last_commit(request.repo_name, new_commit)
    invalidate_repo(request.repo_name)

    return {
        "message": "Incremental re-index complete",
        "repository": request.repo_name,
        "files_changed": len(files_to_reindex) + len(files_deleted),
        "files_updated_or_added": files_to_reindex,
        "files_deleted": files_deleted,
        "new_chunks_added": len(new_chunks)
    }

@router.post("/search")
def search(request: SearchRequest, current_user: User = Depends(get_current_user)):
    query_embedding = create_embedding(request.question)
    results = search_similar_chunks(query_embedding, repo_name=request.repo_name)

    return {
    "documents": results["documents"][0],
    "files": results["metadatas"][0],
    "distances": results["distances"][0]
}

@router.post("/ask")
def ask_repository_question(request: SearchRequest, current_user: User = Depends(get_current_user)):
    if not request.repo_name:
        raise HTTPException(
            status_code=400,
            detail="repo_name is required so search only looks at the repo you're asking about."
        )

    cache_key = make_cache_key(request.repo_name, request.question)
    cached_response = get_cached(cache_key)
    if cached_response is not None:
        return cached_response

    query_embedding = create_embedding(request.question)

    vector_results = search_similar_chunks(query_embedding, top_k=15, repo_name=request.repo_name)
    keyword_results = search_keyword(request.question, repo_name=request.repo_name, top_k=15)

    fused_chunks = reciprocal_rank_fusion(vector_results, keyword_results, top_n=15)
    reranked_chunks = rerank(request.question, fused_chunks, top_n=5)

    if is_architecture_question(request.question) and request.repo_name:
        repo_path = os.path.join("data", "repos", request.repo_name)
        if os.path.isdir(repo_path):
            graph = build_import_graph(repo_path)
            graph_summary = summarize_graph_as_text(graph)

            reranked_chunks.insert(0, {
                "content": graph_summary,
                "metadata": {
                    "file": "PROJECT DEPENDENCY GRAPH",
                    "start_line": 0,
                    "end_line": 0
                }
            })

    answer = ask_repository(request.question, reranked_chunks)

    sources = []
    seen = set()
    for chunk in reranked_chunks:
        meta = chunk["metadata"]
        if meta["file"] == "PROJECT DEPENDENCY GRAPH":
            continue
        key = (meta["file"], meta["start_line"], meta["end_line"])
        if key not in seen:
            seen.add(key)
            sources.append({
                "file": meta["file"],
                "start_line": meta["start_line"],
                "end_line": meta["end_line"],
                "language": meta.get("language", "text"),
                "content": chunk["content"]
            })

    result = {
        "question": request.question,
        "answer": answer,
        "sources": sources
    }

    set_cached_for_repo(request.repo_name, cache_key, result)

    return result

@router.get("/architecture/{repo_name}")
def get_architecture(repo_name: str, current_user: User = Depends(get_current_user)):
    repo_path = os.path.join("data", "repos", repo_name)

    if not os.path.isdir(repo_path):
        raise HTTPException(
            status_code=404,
            detail=f"No folder found at '{os.path.abspath(repo_path)}'."
        )

    graph = build_import_graph(repo_path)

    return {
        "repository": repo_name,
        "total_files": graph.number_of_nodes(),
        "total_dependencies": graph.number_of_edges(),
        "graph": graph_to_dict(graph)
    }

@router.get("/architecture/{repo_name}/diagram")
def get_architecture_diagram(repo_name: str, current_user: User = Depends(get_current_user)):
    repo_path = os.path.join("data", "repos", repo_name)

    if not os.path.isdir(repo_path):
        raise HTTPException(
            status_code=404,
            detail=f"No folder found at '{os.path.abspath(repo_path)}'."
        )

    graph = build_import_graph(repo_path)

    return {
        "repository": repo_name,
        "mermaid": graph_to_mermaid(graph)
    }

@router.post("/generate-docs")
def generate_docs(request: DocRequest, current_user: User = Depends(get_current_user)):
    chunks = get_file_chunks(request.repo_name, request.file)

    if len(chunks) == 0:
        raise HTTPException(
            status_code=404,
            detail=f"No indexed chunks found for '{request.file}' in repo '{request.repo_name}'. "
                   f"Check the file path matches exactly what /ask returns in its citations."
        )

    code_content = reconstruct_file_content(chunks)
    documentation = generate_documentation(request.file, code_content)

    return {
        "repository": request.repo_name,
        "file": request.file,
        "documentation": documentation
    }

@router.post("/generate-tests")
def generate_test_file(request: TestRequest, current_user: User = Depends(get_current_user)):
    chunks = get_file_chunks(request.repo_name, request.file)

    if len(chunks) == 0:
        raise HTTPException(
            status_code=404,
            detail=f"No indexed chunks found for '{request.file}' in repo '{request.repo_name}'. "
                   f"Check the file path matches exactly what /ask returns in its citations."
        )

    code_content = reconstruct_file_content(chunks)
    style_example = find_existing_test_file(request.repo_name, request.file)

    tests = generate_tests(request.file, code_content, style_example)

    return {
        "repository": request.repo_name,
        "file": request.file,
        "used_style_reference": style_example["file"] if style_example else None,
        "tests": tests
    }

@router.post("/explain-bug")
def explain_bug_route(request: BugRequest, current_user: User = Depends(get_current_user)):
    if not request.repo_name:
        raise HTTPException(
            status_code=400,
            detail="repo_name is required so search only looks at the repo the bug is in."
        )

    query_embedding = create_embedding(request.error_message)

    vector_results = search_similar_chunks(query_embedding, top_k=15, repo_name=request.repo_name)
    keyword_results = search_keyword(request.error_message, repo_name=request.repo_name, top_k=15)

    fused_chunks = reciprocal_rank_fusion(vector_results, keyword_results, top_n=15)
    reranked_chunks = rerank(request.error_message, fused_chunks, top_n=5)

    diagnosis = explain_bug(request.error_message, reranked_chunks)

    sources = []
    seen = set()
    for chunk in reranked_chunks:
        meta = chunk["metadata"]
        key = (meta["file"], meta["start_line"], meta["end_line"])
        if key not in seen:
            seen.add(key)
            sources.append({
                "file": meta["file"],
                "start_line": meta["start_line"],
                "end_line": meta["end_line"]
            })

    return {
        "error_message": request.error_message,
        "diagnosis": diagnosis,
        "sources": sources
    }

@router.get("/test-gemini")
def test_gemini(current_user: User = Depends(get_current_user)):
    answer = ask_gemini("Say Hello and tell me the what is rag in one sentence.")
    return {
        "response": answer
    }
