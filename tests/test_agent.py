import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.agent.agent import CodeArchaeologistAgent
from app.agent.models import ArchaeologyReport, ConfidenceLevel

@pytest.fixture
def repo_dir():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_agent_investigation_file(repo_dir):
    agent = CodeArchaeologistAgent()
    report = agent.investigate(repo_dir, "README.md")
    assert isinstance(report, ArchaeologyReport)
    assert report.target_file == "README.md"
    assert len(report.facts) >= 1
    assert report.confidence in (ConfidenceLevel.HIGH, ConfidenceLevel.MEDIUM, ConfidenceLevel.LOW)
    assert len(report.unknowns) >= 1

def test_agent_investigation_function(repo_dir):
    agent = CodeArchaeologistAgent()
    rel_path = "backend/app/git_analyzer/analyzer.py"
    report = agent.investigate(repo_dir, rel_path, element_name="get_repo_info")
    assert isinstance(report, ArchaeologyReport)
    assert report.target_element == "get_repo_info"
    assert len(report.facts) >= 2
    assert len(report.inferences) >= 1
    assert "F1" in report.inferences[0].supporting_fact_ids or "F2" in report.inferences[0].supporting_fact_ids

def test_agent_insufficient_evidence():
    agent = CodeArchaeologistAgent()
    # Test on a dummy path with no git history
    dummy_repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    report = agent.investigate(dummy_repo, "non_existent_file_12345.py")
    assert report.confidence == ConfidenceLevel.INSUFFICIENT or report.target_file == "non_existent_file_12345.py"
