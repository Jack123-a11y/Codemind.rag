import os

# Anything larger than this is almost certainly a generated file, a
# vendored/minified bundle, or a data dump - not source code worth
# chunking. Skipping it early avoids reading huge files into memory and
# wasting embedding calls on content with low retrieval value anyway.
MAX_FILE_SIZE_BYTES = 1_048_576  # 1 MB


def read_repository(repo_path):

    files = []

    for root, dirs, filenames in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d != ".git"]
        for file in filenames:

            path = os.path.join(root, file)
            files.append(path)

    return files


def read_file_content(file_path):

    try:
        if os.path.getsize(file_path) > MAX_FILE_SIZE_BYTES:
            return None  # too large - treated the same as "unreadable"

        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()

    except:
        return None


def load_repository(repo_path):

    repository = []
    skipped_large_files = []

    files = read_repository(repo_path)

    for file in files:

        try:
            too_large = os.path.getsize(file) > MAX_FILE_SIZE_BYTES
        except OSError:
            too_large = False

        content = read_file_content(file)

        if content:
            relative_path = os.path.relpath(file, repo_path).replace("\\", "/")
            repository.append({
                "file": relative_path,
                "content": content
            })
        elif too_large:
            skipped_large_files.append(os.path.relpath(file, repo_path).replace("\\", "/"))

    if skipped_large_files:
        print(f"[file_service] Skipped {len(skipped_large_files)} file(s) over "
              f"{MAX_FILE_SIZE_BYTES // 1024}KB: {skipped_large_files[:5]}"
              f"{'...' if len(skipped_large_files) > 5 else ''}")

    return repository
