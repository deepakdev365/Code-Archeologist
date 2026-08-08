import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.skills.code_history import CodeHistorySkill, CodeHistoryResult

@pytest.fixture
def repo_dir():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_code_history_skill_file(repo_dir):
    result = CodeHistorySkill.run(repo_dir, "README.md")
    assert isinstance(result, CodeHistoryResult)
    assert result.target.file_path == "README.md"
    assert len(result.history) >= 1
    assert len(result.blame) >= 1
    assert len(result.evidence) >= 1

def test_code_history_skill_function(repo_dir):
    rel_path = "backend/app/git_analyzer/analyzer.py"
    result = CodeHistorySkill.run(repo_dir, rel_path, element_name="get_repo_info")
    assert isinstance(result, CodeHistoryResult)
    assert result.target.element_name == "get_repo_info"
    assert result.target.element_type == "method" or result.target.element_type == "function"
    assert result.target.line_start > 1
    assert len(result.usage) >= 1

def test_code_history_invalid_repo():
    with pytest.raises(ValueError):
        CodeHistorySkill.run("C:\\InvalidFolder_12345", "README.md")
