import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

def test_project_structure():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    assert os.path.exists(os.path.join(base_dir, "backend"))
    assert os.path.exists(os.path.join(base_dir, "frontend"))
    assert os.path.exists(os.path.join(base_dir, "tests"))
    assert os.path.exists(os.path.join(base_dir, "README.md"))
    assert os.path.exists(os.path.join(base_dir, "ARCHITECTURE.md"))
    assert os.path.exists(os.path.join(base_dir, "AGENTS.md"))
    assert os.path.exists(os.path.join(base_dir, "AGENTS_AND_SKILLS.md"))
    assert os.path.exists(os.path.join(base_dir, ".env.example"))
    assert os.path.exists(os.path.join(base_dir, ".gitignore"))

def test_backend_import():
    from app.main import app
    assert app.title == "Code Archeologist API"

