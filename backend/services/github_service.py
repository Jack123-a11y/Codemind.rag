from git import Repo
import os


def clone_repository(repo_url: str, github_token: str = None):

    cleaned_url = repo_url.rstrip("/")
    if cleaned_url.endswith(".git"):
        cleaned_url = cleaned_url[:-4]

    parts = cleaned_url.split("/")
    if len(parts) < 2:
        raise ValueError(f"Could not determine owner/repo from URL: {repo_url}")

    # Using owner+repo, not just repo - two DIFFERENT repos that happen
    # to share a name (alice/app vs bob/app) must never collide into the
    # same folder/identity. "__" is used as a separator since it's very
    # unlikely to appear in a real GitHub username or repo name, and
    # keeps repo_name a single flat, path-safe token (no literal "/",
    # which would otherwise break URL path parameters like
    # /architecture/{repo_name}).
    owner = parts[-2]
    repo = parts[-1]
    repo_name = f"{owner}__{repo}"

    destination = os.path.join("data", "repos", repo_name)

    if os.path.exists(destination):
        return False, destination

    clone_url = repo_url
    if github_token:
        if not repo_url.startswith("https://"):
            raise ValueError("A GitHub token can only be used with an https:// URL.")
        # GitHub accepts a personal access token as the "username" portion
        # of an HTTPS clone URL - this is the standard way to authenticate
        # a clone without an interactive login prompt.
        clone_url = repo_url.replace("https://", f"https://{github_token}@", 1)

    try:
        Repo.clone_from(clone_url, destination)
    except Exception as e:
        # CRITICAL: GitPython's exceptions often include the full command
        # or URL it tried to run - which would include the token in
        # plaintext. Scrub it out before this message goes anywhere
        # (logs, API response, anywhere) - otherwise a failed private
        # clone could leak the user's token right back to them in an
        # error message, or into server logs.
        error_message = str(e)
        if github_token:
            error_message = error_message.replace(github_token, "***REDACTED***")
        raise RuntimeError(f"Failed to clone repository: {error_message}")

    return True, destination


def get_current_commit(repo_path):
    repo = Repo(repo_path)
    return repo.head.commit.hexsha


def pull_latest_changes(repo_path):
    """
    Pulls the latest changes and returns (old_commit, new_commit) so the
    caller can diff between them.
    """
    repo = Repo(repo_path)
    old_commit = repo.head.commit.hexsha

    repo.remotes.origin.pull()

    new_commit = repo.head.commit.hexsha
    return old_commit, new_commit


def get_changed_files(repo_path, old_commit, new_commit):
    """
    Returns a list of (status, file_path) tuples - status is 'A' (added),
    'M' (modified), or 'D' (deleted). Renames come back from git as a
    single R entry with two paths; those get split into a D (old path)
    and A (new path) so the caller only ever has to handle three cases,
    not a fourth "rename" case with two paths bundled together.
    """
    repo = Repo(repo_path)
    diff_output = repo.git.diff(old_commit, new_commit, name_status=True)

    if not diff_output.strip():
        return []

    changed = []
    for line in diff_output.strip().split("\n"):
        parts = line.split("\t")
        status = parts[0]

        if status.startswith("R"):
            old_path, new_path = parts[1], parts[2]
            changed.append(("D", old_path))
            changed.append(("A", new_path))
        else:
            changed.append((status[0], parts[1]))

    return changed
