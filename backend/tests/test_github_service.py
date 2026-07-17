import os
import shutil
import pytest
from unittest.mock import patch
from backend.services.github_service import clone_repository


@pytest.fixture(autouse=True)
def cleanup_test_repos():
    yield
    for name in ["alice__app", "bob__app", "user__test-repo"]:
        path = os.path.join("data", "repos", name)
        if os.path.isdir(path):
            shutil.rmtree(path)


def test_repo_name_includes_owner_not_just_repo():
    with patch("backend.services.github_service.Repo.clone_from"):
        cloned, location = clone_repository("https://github.com/user/test-repo.git")

    assert location == os.path.join("data", "repos", "user__test-repo")


def test_different_owners_same_repo_name_do_not_collide():
    # This is the actual bug being fixed - two DIFFERENT repos that
    # happen to share the same trailing name (alice/app vs bob/app)
    # must resolve to different identities.
    with patch("backend.services.github_service.Repo.clone_from"):
        _, location_alice = clone_repository("https://github.com/alice/app.git")

    with patch("backend.services.github_service.Repo.clone_from"):
        _, location_bob = clone_repository("https://github.com/bob/app.git")

    assert location_alice != location_bob
    assert "alice__app" in location_alice
    assert "bob__app" in location_bob


def test_injects_token_into_clone_url():
    with patch("backend.services.github_service.Repo.clone_from") as mock_clone:
        clone_repository("https://github.com/user/test-repo.git", github_token="fake_token_123")

    called_url = mock_clone.call_args[0][0]
    assert "fake_token_123@github.com" in called_url


def test_no_token_leaves_url_unchanged():
    with patch("backend.services.github_service.Repo.clone_from") as mock_clone:
        clone_repository("https://github.com/user/test-repo.git")

    called_url = mock_clone.call_args[0][0]
    assert called_url == "https://github.com/user/test-repo.git"


def test_token_is_redacted_from_error_message_on_clone_failure():
    with patch("backend.services.github_service.Repo.clone_from") as mock_clone:
        mock_clone.side_effect = Exception(
            "fatal: could not read from 'https://fake_token_123@github.com/user/test-repo.git'"
        )

        with pytest.raises(RuntimeError) as exc_info:
            clone_repository("https://github.com/user/test-repo.git", github_token="fake_token_123")

    assert "fake_token_123" not in str(exc_info.value)
    assert "REDACTED" in str(exc_info.value)
