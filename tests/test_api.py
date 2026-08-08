import os
import sys
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.main import app
from app.github.github_manager import GitHubManager

client = TestClient(app)

@pytest.fixture
def repo_dir():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_github_url_validation():
    assert GitHubManager.is_github_url("https://github.com/deepakdev365/Code-Archeologist") is True
    assert GitHubManager.is_github_url("https://github.com/user/repo.git") is True
    assert GitHubManager.is_github_url("https://invalid-url.com/something") is False

def test_api_register_and_info(repo_dir):
    res = client.post("/api/repos/register", json={"path_or_url": repo_dir})
    assert res.status_code == 200
    data = res.json()
    assert data["repo_name"] is not None
    assert len(data["files"]) > 0

    res_info = client.get("/api/repos/info", params={"repo_path": repo_dir})
    assert res_info.status_code == 200
    assert res_info.json()["commit_count"] >= 1

def test_api_files_and_content(repo_dir):
    res = client.get("/api/repos/files", params={"repo_path": repo_dir})
    assert res.status_code == 200
    files = res.json()["files"]
    assert "README.md" in files

    res_content = client.get("/api/repos/file-content", params={"repo_path": repo_dir, "file_path": "README.md"})
    assert res_content.status_code == 200
    assert "Code Archeologist" in res_content.json()["content"]

def test_api_elements(repo_dir):
    res = client.post("/api/repos/elements", json={"repo_path": repo_dir, "file_path": "backend/app/git_analyzer/analyzer.py"})
    assert res.status_code == 200
    data = res.json()
    assert data["syntax_valid"] is True
    elem_names = [e["name"] for e in data["elements"]]
    assert "get_repo_info" in elem_names

def test_api_archaeology_analyze(repo_dir):
    res = client.post("/api/archaeology/analyze", json={
        "repo_path": repo_dir,
        "file_path": "README.md"
    })
    assert res.status_code == 200
    report = res.json()
    assert report["target_file"] == "README.md"
    assert len(report["facts"]) >= 1
    assert "confidence" in report
