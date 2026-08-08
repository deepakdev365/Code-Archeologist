import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.git_analyzer.analyzer import GitAnalyzer
from app.code_analyzer.analyzer import CodeAnalyzer
from app.skills.code_history import CodeHistorySkill
from app.agent.agent import CodeArchaeologistAgent
from app.agent.models import ArchaeologyReport, ConfidenceLevel

@pytest.fixture
def repo_dir():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_full_e2e_archaeology_workflow(repo_dir):
    """
    End-to-End verification test:
    Repository registration -> File & Element discovery -> CodeHistorySkill -> CodeArchaeologistAgent -> Grounded Report
    """
    # 1. Verify Git Repository
    assert GitAnalyzer.is_valid_repo(repo_dir) is True
    repo_info = GitAnalyzer.get_repo_info(repo_dir)
    assert repo_info["commit_count"] >= 1

    # 2. Discover Code Elements
    target_file = "backend/app/git_analyzer/analyzer.py"
    parse_result = CodeAnalyzer.parse_file(os.path.join(repo_dir, target_file))
    assert parse_result.syntax_valid is True
    assert len(parse_result.elements) >= 1

    target_method = "get_repo_info"
    found = any(e.name == target_method for e in parse_result.elements)
    assert found is True

    # 3. Execute CodeHistorySkill
    evidence = CodeHistorySkill.run(repo_dir, target_file, element_name=target_method)
    assert evidence.target.element_name == target_method
    assert len(evidence.history) >= 1
    assert len(evidence.blame) >= 1

    # 4. Execute CodeArchaeologistAgent
    agent = CodeArchaeologistAgent()
    report = agent.investigate(repo_dir, target_file, element_name=target_method)
    
    assert isinstance(report, ArchaeologyReport)
    assert report.target_file == target_file
    assert report.target_element == target_method
    assert len(report.facts) >= 2
    assert len(report.inferences) >= 1
    assert len(report.unknowns) >= 1
    assert len(report.timeline) >= 1
    assert report.confidence in (ConfidenceLevel.HIGH, ConfidenceLevel.MEDIUM, ConfidenceLevel.LOW)
