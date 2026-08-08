# Custom Agent & Custom Skill Specifications

---

## 1. CodeArchaeologistAgent

### Purpose
Given a selected code element and structured repository evidence, reconstruct the likely purpose and historical context of that code without fabricating history.

### Responsibilities
1. Analyze supplied evidence collected by `CodeHistorySkill`.
2. Identify historical changes over time.
3. Determine how code is currently used across the repository.
4. Identify related unit test files.
5. Ground claims strictly in facts.
6. Clearly label Facts, Inferences, and Unknowns.
7. Declare "Insufficient evidence" when commit history or source context is missing.

### Inputs
- `repo_path`: Path to local Git repository.
- `file_path`: Relative file path.
- `element_name`: Optional target function/class name.
- `line_number`: Optional line number.

### Output (`ArchaeologyReport`)
```json
{
  "target_file": "backend/app/git_analyzer/analyzer.py",
  "target_element": "get_repo_info",
  "element_type": "method",
  "summary": "Retrieves repository metadata including branch and commit count.",
  "purpose": "Introduced to supply Git repository info for API endpoints.",
  "confidence": "High",
  "facts": [
    {
      "id": "F1",
      "category": "Git History",
      "description": "Commit 10fb656 by Code Archeologist: 'Code Archeologist: Phase 2 Implementation'",
      "source": "git_commit"
    }
  ],
  "inferences": [
    {
      "id": "I1",
      "claim": "get_repo_info is an active dependency used by API endpoints.",
      "supporting_fact_ids": ["F1"],
      "reasoning": "Identified active call invocations in router.py."
    }
  ],
  "unknowns": [
    {
      "topic": "Original Business Requirement",
      "explanation": "External issue tracker ticket is not recorded in the repository."
    }
  ],
  "timeline": [],
  "related_files": ["backend/app/api/router.py"],
  "related_commits": ["10fb656"]
}
```

---

## 2. CodeHistorySkill

### Purpose
Aggregates deterministic evidence about a target code element (file, function, class) from Git history and AST structure.

### Responsibilities
- Query Git history for targeted file and line range using `GitAnalyzer`.
- Retrieve blame data (author, date, commit hash) for each line.
- Extract commit diffs and commit messages touching the element.
- Identify AST definitions (parameters, return types, docstrings) using `CodeAnalyzer`.
- Discover call usages across the codebase (`CodeAnalyzer.find_usages`).
- Locate related test files (`CodeAnalyzer.find_related_tests`).

### Input Parameters
- `repo_path`: Path to target repository directory.
- `file_path`: Target file relative path.
- `element_name`: Target function, method, or class name.
- `line_number`: Target line number.

### Output Schema (`CodeHistoryResult`)
Contains `target`, `history`, `commits`, `blame`, `usage`, `related_files`, `tests`, and `evidence`.
