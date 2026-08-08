import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.git_analyzer.analyzer import GitAnalyzer

@pytest.fixture
def repo_dir():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_is_valid_repo(repo_dir):
    assert GitAnalyzer.is_valid_repo(repo_dir) is True
    assert GitAnalyzer.is_valid_repo("C:\\NonExistentDirectory_12345") is False

def test_get_repo_info(repo_dir):
    info = GitAnalyzer.get_repo_info(repo_dir)
    assert "name" in info
    assert "current_branch" in info
    assert info["commit_count"] >= 1
    assert "path" in info

def test_get_recent_commits(repo_dir):
    commits = GitAnalyzer.get_recent_commits(repo_dir, limit=5)
    assert isinstance(commits, list)
    assert len(commits) > 0
    first = commits[0]
    assert "hash" in first
    assert "short_hash" in first
    assert "author" in first
    assert "date" in first
    assert "message" in first

def test_get_file_history(repo_dir):
    history = GitAnalyzer.get_file_history(repo_dir, "README.md")
    assert isinstance(history, list)
    assert len(history) >= 1
    assert any("Initial commit" in h["message"] or "Code Archeologist" in h["message"] for h in history)

def test_get_blame(repo_dir):
    blame = GitAnalyzer.get_blame(repo_dir, "README.md", start_line=1, end_line=5)
    assert isinstance(blame, list)
    assert len(blame) == 5
    assert blame[0]["line_number"] == 1
    assert "Code Archeologist" in blame[0]["content"]

def test_get_commit_diff(repo_dir):
    commits = GitAnalyzer.get_recent_commits(repo_dir, limit=1)
    diffs = GitAnalyzer.get_commit_diff(repo_dir, commits[0]["hash"])
    assert isinstance(diffs, list)
    assert len(diffs) > 0
    assert "change_type" in diffs[0]

def test_invalid_repo_error_handling():
    with pytest.raises(ValueError):
        GitAnalyzer.get_repo_info("C:\\InvalidRepoFolder_12345")
