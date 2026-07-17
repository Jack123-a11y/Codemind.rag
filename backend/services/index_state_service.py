import json
import os

STATE_FILE = os.path.join("data", "index_state.json")


def _load_state():
    if not os.path.exists(STATE_FILE):
        return {}
    with open(STATE_FILE, "r") as f:
        return json.load(f)


def _save_state(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    with open(STATE_FILE, "w") as f:
        json.dump(state, f, indent=2)


def get_last_commit(repo_name):
    """Returns None if this repo has never been indexed before - the
    caller should treat that as 'do a full index, not an incremental one'."""
    state = _load_state()
    return state.get(repo_name)


def save_last_commit(repo_name, commit_hash):
    state = _load_state()
    state[repo_name] = commit_hash
    _save_state(state)


def clear_last_commit(repo_name):
    state = _load_state()
    state.pop(repo_name, None)
    _save_state(state)
