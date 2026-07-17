import time
from backend.services import cache_service as cs


def test_cache_miss_when_nothing_stored():
    key = cs.make_cache_key("test_repo_1", "a question nobody asked yet")
    assert cs.get_cached(key) is None


def test_cache_hit_after_setting():
    key = cs.make_cache_key("test_repo_2", "where is login")
    cs.set_cached_for_repo("test_repo_2", key, {"answer": "in auth.py"})
    assert cs.get_cached(key) == {"answer": "in auth.py"}


def test_question_normalization_hits_same_key():
    key1 = cs.make_cache_key("test_repo_3", "How does auth work?")
    key2 = cs.make_cache_key("test_repo_3", "  how does auth work?  ")
    assert key1 == key2


def test_entry_expires_after_ttl():
    key = cs.make_cache_key("test_repo_4", "short lived question")
    cs.set_cached_for_repo("test_repo_4", key, {"answer": "temp"}, ttl_seconds=1)
    assert cs.get_cached(key) is not None
    time.sleep(1.2)
    assert cs.get_cached(key) is None


def test_invalidate_repo_clears_only_that_repos_entries():
    key_a = cs.make_cache_key("repo_a", "question")
    key_b = cs.make_cache_key("repo_b", "question")
    cs.set_cached_for_repo("repo_a", key_a, {"answer": "a"})
    cs.set_cached_for_repo("repo_b", key_b, {"answer": "b"})

    cs.invalidate_repo("repo_a")

    assert cs.get_cached(key_a) is None
    assert cs.get_cached(key_b) is not None  # untouched
