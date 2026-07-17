import time
import hashlib

# In-memory cache: {cache_key: {"value": ..., "expires_at": ...}}
# Simple dict, not Redis - fine for a single-server deployment. If this
# ever runs across multiple server processes/instances, an in-memory
# dict wouldn't be shared between them and you'd need a real external
# cache (Redis) instead - worth knowing as the real limitation of this
# approach, not hidden.
_cache = {}

DEFAULT_TTL_SECONDS = 600  # 10 minutes


def make_cache_key(repo_name: str, question: str) -> str:
    """
    Normalizes the question (lowercase, stripped) so "How does auth work?"
    and "how does auth work?" hit the same cache entry, then hashes it -
    not for security here, just to keep keys a fixed short length
    regardless of how long the question text is.
    """
    normalized = f"{repo_name}::{question.strip().lower()}"
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def get_cached(key: str):
    entry = _cache.get(key)
    if entry is None:
        return None

    if time.time() > entry["expires_at"]:
        del _cache[key]  # expired - clean it up rather than leave dead weight
        return None

    return entry["value"]


def set_cached(key: str, value, ttl_seconds: int = DEFAULT_TTL_SECONDS):
    _cache[key] = {
        "value": value,
        "expires_at": time.time() + ttl_seconds
    }


def invalidate_repo(repo_name: str):
    """
    Called whenever a repo's underlying data actually changes (re-index,
    delete) - without this, a cached answer from before the change could
    keep being served as if it were still current, which would be worse
    than no caching at all.
    """
    prefix_hint = f"{repo_name}::"
    # Cache keys are hashes, not readable strings, so we can't filter by
    # prefix directly - instead we track which repo each key belongs to
    # separately. See _key_owners below.
    keys_to_remove = [k for k, owner in _key_owners.items() if owner == repo_name]
    for key in keys_to_remove:
        _cache.pop(key, None)
        _key_owners.pop(key, None)


# Tracks which repo_name each cache key belongs to, purely so
# invalidate_repo() can find and clear the right entries without being
# able to reverse a hash back into its original text.
_key_owners = {}


def set_cached_for_repo(repo_name: str, key: str, value, ttl_seconds: int = DEFAULT_TTL_SECONDS):
    set_cached(key, value, ttl_seconds)
    _key_owners[key] = repo_name
