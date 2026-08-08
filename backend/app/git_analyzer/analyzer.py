import os
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import git
from git.exc import InvalidGitRepositoryError, NoSuchPathError, GitCommandError

class GitAnalyzer:
    """Core Git repository analyzer using GitPython."""

    @staticmethod
    def is_valid_repo(repo_path: str) -> bool:
        """Check if the provided directory is a valid Git repository."""
        if not os.path.exists(repo_path):
            return False
        try:
            _ = git.Repo(repo_path, search_parent_directories=True)
            return True
        except (InvalidGitRepositoryError, NoSuchPathError):
            return False

    @classmethod
    def get_repo_info(cls, repo_path: str) -> Dict[str, Any]:
        """Retrieve repository metadata including name, branch, and commit count."""
        if not cls.is_valid_repo(repo_path):
            raise ValueError(f"Invalid Git repository path: '{repo_path}'")

        repo = git.Repo(repo_path, search_parent_directories=True)
        repo_name = os.path.basename(os.path.abspath(repo.working_tree_dir or repo_path))

        try:
            current_branch = repo.active_branch.name
        except TypeError:
            current_branch = "HEAD (detached)"

        try:
            commit_count = len(list(repo.iter_commits()))
        except (GitCommandError, ValueError):
            commit_count = 0

        return {
            "name": repo_name,
            "path": os.path.abspath(repo.working_tree_dir or repo_path),
            "current_branch": current_branch,
            "commit_count": commit_count,
            "is_dirty": repo.is_dirty()
        }

    @classmethod
    def get_recent_commits(
        cls, repo_path: str, limit: int = 50, file_path: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve recent commits for the repository or a specific file."""
        if not cls.is_valid_repo(repo_path):
            raise ValueError(f"Invalid Git repository path: '{repo_path}'")

        repo = git.Repo(repo_path, search_parent_directories=True)
        commits_data = []

        kwargs: Dict[str, Any] = {"max_count": limit}
        if file_path:
            norm_file = file_path.replace("\\", "/").lstrip("/")
            kwargs["paths"] = norm_file

        try:
            for commit in repo.iter_commits(**kwargs):
                commit_dt = datetime.fromtimestamp(commit.committed_date, tz=timezone.utc)
                commits_data.append({
                    "hash": commit.hexsha,
                    "short_hash": commit.hexsha[:7],
                    "author": commit.author.name or "Unknown",
                    "email": commit.author.email or "",
                    "date": commit_dt.isoformat(),
                    "message": commit.message.strip(),
                    "summary": commit.summary.strip()
                })
        except GitCommandError as e:
            # Empty repo or invalid branch
            pass

        return commits_data

    @classmethod
    def get_file_history(cls, repo_path: str, file_path: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieve commit history specific to a file."""
        return cls.get_recent_commits(repo_path, limit=limit, file_path=file_path)

    @classmethod
    def get_blame(
        cls, repo_path: str, file_path: str, start_line: Optional[int] = None, end_line: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Retrieve line-by-line git blame information for a file."""
        if not cls.is_valid_repo(repo_path):
            raise ValueError(f"Invalid Git repository path: '{repo_path}'")

        repo = git.Repo(repo_path, search_parent_directories=True)
        working_dir = repo.working_tree_dir or repo_path

        rel_path = file_path
        if os.path.isabs(file_path):
            rel_path = os.path.relpath(file_path, working_dir)
        rel_path = rel_path.replace("\\", "/").lstrip("/")

        full_path = os.path.join(working_dir, rel_path)
        if not os.path.exists(full_path):
            raise FileNotFoundError(f"File not found in repository: '{file_path}'")

        blame_entries = []
        try:
            raw_blame = repo.blame('HEAD', rel_path)
            current_line = 1

            for commit, lines in raw_blame:
                commit_dt = datetime.fromtimestamp(commit.committed_date, tz=timezone.utc)
                for line_text in lines:
                    if (start_line is None or current_line >= start_line) and \
                       (end_line is None or current_line <= end_line):
                        blame_entries.append({
                            "line_number": current_line,
                            "commit_hash": commit.hexsha,
                            "short_hash": commit.hexsha[:7],
                            "author": commit.author.name or "Unknown",
                            "date": commit_dt.isoformat(),
                            "message": commit.summary.strip(),
                            "content": line_text.rstrip("\r\n")
                        })
                    current_line += 1
        except GitCommandError:
            # File uncommitted or not tracked by git yet
            if os.path.exists(full_path):
                with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                    for idx, line in enumerate(f, start=1):
                        if (start_line is None or idx >= start_line) and \
                           (end_line is None or idx <= end_line):
                            blame_entries.append({
                                "line_number": idx,
                                "commit_hash": "0000000000000000000000000000000000000000",
                                "short_hash": "uncommitted",
                                "author": "Working Directory",
                                "date": datetime.now(timezone.utc).isoformat(),
                                "message": "Uncommitted local changes",
                                "content": line.rstrip("\r\n")
                            })

        return blame_entries

    @classmethod
    def get_commit_diff(cls, repo_path: str, commit_hash: str) -> List[Dict[str, Any]]:
        """Retrieve file diffs introduced in a specific commit."""
        if not cls.is_valid_repo(repo_path):
            raise ValueError(f"Invalid Git repository path: '{repo_path}'")

        repo = git.Repo(repo_path, search_parent_directories=True)
        commit = repo.commit(commit_hash)

        diffs = []
        if commit.parents:
            parent = commit.parents[0]
            raw_diffs = parent.diff(commit, create_patch=True)
        else:
            # Root commit
            raw_diffs = commit.diff(git.NULL_TREE, create_patch=True)

        for d in raw_diffs:
            patch_str = ""
            if d.diff:
                try:
                    patch_str = d.diff.decode('utf-8', errors='replace')
                except Exception:
                    patch_str = str(d.diff)

            change_type = "M"
            if d.new_file:
                change_type = "A"
            elif d.deleted_file:
                change_type = "D"
            elif d.renamed_file:
                change_type = "R"

            diffs.append({
                "a_path": d.a_path,
                "b_path": d.b_path,
                "change_type": change_type,
                "diff": patch_str
            })

        return diffs
