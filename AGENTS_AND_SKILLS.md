# AGENTS_AND_SKILLS.md

This document details the agent definitions and custom skills used in Code Archeologist.

---

## 1. CodeHistorySkill

### Purpose
Aggregates deterministic evidence about a target code element (file, function, class) from Git history and AST structure.

### Responsibilities
- Query Git history for the targeted file and line range.
- Retrieve blame data (author, date, commit hash) for each line.
- Extract commit diffs and commit messages touching the element.
- Identify AST definitions (parameters, return types, docstrings).
- Discover usages across the codebase.
- Locate related test files.

### Input Schema
```json
{
  "repo_path": "path/to/repo",
  "file_path": "src/services/user.py",
  "element_name": "validate_user_profile"
}
```

### Output Schema (`CodeHistoryResult`)
```json
{
  "target": {
    "file_path": "src/services/user.py",
    "element_name": "validate_user_profile",
    "element_type": "function",
    "line_start": 12,
    "line_end": 35
  },
  "history": [
    {
      "commit_hash": "abc1234",
      "author": "Alice",
      "date": "2024-02-10T14:30:00Z",
      "message": "Add user validation"
    }
  ],
  "blame": [],
  "usage": [],
  "related_files": [],
  "tests": [],
  "docstrings": "Validates user profile parameters before database insert."
}
```

---

## 2. CodeArchaeologistAgent

### Purpose
Synthesizes collected evidence to answer "Why does this code exist?" while guaranteeing zero hallucinated repository history.

### Inputs
- Structured output from `CodeHistorySkill`.
- Target code element metadata.

### Outputs (`ArchaeologyReport`)
- **Summary**: Concise overview of the code's function.
- **Purpose**: Grounded explanation of why the code exists.
- **Facts**: Bullet points directly verified from Git and AST.
- **Inferences**: Reasonable inferences based strictly on facts.
- **Unknowns**: Transparent gaps where evidence is missing.
- **Confidence**: High / Medium / Low / Insufficient Evidence.
- **Timeline**: Commit evolution items.
