import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.code_analyzer.analyzer import CodeAnalyzer
from app.code_analyzer.base_parser import ElementType

@pytest.fixture
def repo_dir():
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_python_parsing():
    sample_code = '''"""Module docstring."""
import os
from datetime import datetime

class UserProfile:
    """User profile class."""
    def __init__(self, username: str):
        self.username = username

    def update_email(self, email: str) -> bool:
        """Update user email address."""
        return True

def calculate_score(val: int) -> int:
    return val * 10
'''
    res = CodeAnalyzer.parse_file("sample.py", sample_code)
    assert res.syntax_valid is True
    assert res.language == "python"
    assert len(res.imports) == 2

    elements = {e.name: e for e in res.elements}
    assert "UserProfile" in elements
    assert elements["UserProfile"].element_type == ElementType.CLASS
    assert "update_email" in elements
    assert elements["update_email"].element_type == ElementType.METHOD
    assert elements["update_email"].parent == "UserProfile"
    assert "calculate_score" in elements
    assert elements["calculate_score"].element_type == ElementType.FUNCTION

def test_js_ts_parsing():
    sample_code = '''import { useState } from 'react';

export class MentorService {
    async assignMentor(studentId: string, mentorId: string): Promise<boolean> {
        return true;
    }
}

export const validateAssignment = (studentId: string) => {
    return studentId.length > 0;
};
'''
    res = CodeAnalyzer.parse_file("mentorService.ts", sample_code)
    assert res.syntax_valid is True
    assert res.language == "typescript"
    
    element_names = [e.name for e in res.elements]
    assert "MentorService" in element_names
    assert "assignMentor" in element_names
    assert "validateAssignment" in element_names

def test_java_parsing():
    sample_code = '''package com.archeologist;

import java.util.List;

public class MentorController {
    public boolean checkDuplicateAssignment(String mentorId, String studentId) {
        return false;
    }
}
'''
    res = CodeAnalyzer.parse_file("MentorController.java", sample_code)
    assert res.syntax_valid is True
    assert res.language == "java"
    
    element_names = [e.name for e in res.elements]
    assert "MentorController" in element_names
    assert "checkDuplicateAssignment" in element_names

def test_find_usages_and_tests(repo_dir):
    usages = CodeAnalyzer.find_usages(repo_dir, "test_project_structure")
    assert isinstance(usages, list)
    assert len(usages) >= 1

    tests = CodeAnalyzer.find_related_tests(repo_dir, "test_project_structure", "tests/test_foundation.py")
    assert isinstance(tests, list)
    assert len(tests) >= 1
