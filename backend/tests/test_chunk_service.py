from backend.services.chunk_service import chunk_text


SAMPLE_CODE = '''def login(username, password):
    user = db.find_user(username)
    if user and check_password(password, user.hash):
        return create_session(user)
    raise AuthError("Invalid credentials")


def logout(session_id):
    db.delete_session(session_id)
'''


def test_chunk_text_returns_nonempty_chunks():
    chunks = chunk_text(SAMPLE_CODE, ".py")
    assert len(chunks) > 0


def test_chunks_have_valid_line_numbers():
    chunks = chunk_text(SAMPLE_CODE, ".py")
    for chunk in chunks:
        assert chunk["start_line"] >= 1
        assert chunk["end_line"] >= chunk["start_line"]


def test_chunk_content_actually_appears_in_source():
    # Every chunk's text should be findable back in the original source -
    # if this ever failed, it would mean chunking invented content that
    # doesn't correspond to real code, which would break citations.
    chunks = chunk_text(SAMPLE_CODE, ".py")
    for chunk in chunks:
        assert chunk["content"] in SAMPLE_CODE


def test_unknown_extension_falls_back_gracefully():
    # .xyz has no language-aware splitter registered - should still
    # produce chunks via the generic fallback splitter, not crash.
    chunks = chunk_text("some plain text content here", ".xyz")
    assert len(chunks) > 0
