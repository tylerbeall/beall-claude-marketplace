"""List the files whose code changed since a snapshot tree, setting comments and docstrings aside.

Usage: python3 check_notes_only.py <snapshot tree id>
Exits 1 when any file changed by more than its notes.
"""

import ast
import subprocess
import sys
from pathlib import Path

DOCSTRING_OWNERS = (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)


def main(snapshot: str) -> int:
    """Print every file whose code changed since the snapshot, and return 1 if there are any."""

    # Locate the repository so paths resolve from any working directory.
    repo_root = Path(_run_git("rev-parse", "--show-toplevel").strip())

    # List the files that changed since the snapshot.
    changed_paths = _run_git("-C", str(repo_root), "diff", "--name-only", snapshot).splitlines()

    # Keep the files whose code differs once notes are set aside.
    code_changed_paths = [
        path
        for path in changed_paths
        if _code_without_notes(path, _read_snapshot_file(repo_root, snapshot, path))
        != _code_without_notes(path, _read_working_file(repo_root, path))
    ]

    # Report them.
    for path in code_changed_paths:
        print(path)
    return 1 if code_changed_paths else 0


def _run_git(*arguments: str) -> str:
    """Run a git command and return its output."""
    return subprocess.run(["git", *arguments], capture_output=True, text=True, check=True).stdout


def _read_snapshot_file(repo_root: Path, snapshot: str, path: str) -> str | None:
    """Read a file as it stood in the snapshot, or None when it did not exist there."""
    result = subprocess.run(
        ["git", "-C", str(repo_root), "show", f"{snapshot}:{path}"],
        capture_output=True,
        text=True,
    )
    return result.stdout if result.returncode == 0 else None


def _read_working_file(repo_root: Path, path: str) -> str | None:
    """Read a file from the working tree, or None when it has been deleted."""
    file_path = repo_root / path
    return file_path.read_text() if file_path.exists() else None


def _code_without_notes(path: str, source: str | None) -> str | None:
    """Reduce Python source to its syntax tree without docstrings; other files stay as they are.

    Comments never reach the syntax tree. Source that does not parse stays as raw text,
    so any change to it counts as a code change.
    """
    if source is None or not path.endswith(".py"):
        return source
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return source
    for node in ast.walk(tree):
        if not isinstance(node, DOCSTRING_OWNERS) or not node.body:
            continue
        first_statement = node.body[0]
        if (
            isinstance(first_statement, ast.Expr)
            and isinstance(first_statement.value, ast.Constant)
            and isinstance(first_statement.value.value, str)
        ):
            node.body = node.body[1:]
    return ast.dump(tree)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
