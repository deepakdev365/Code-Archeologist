# ARCHITECTURE.md - Code Archeologist

## System Architecture

Code Archeologist is designed around a strict, multi-tiered pipeline:

```
[ Frontend: React + TypeScript UI ]
                 │ (REST API / FastAPI)
                 ▼
[ REST API Layer: backend/app/api/router.py ]
                 │
                 ├──> [ GitHub Sandbox Manager ]
                 │
                 ▼
[ Deterministic Repository Analysis Pipeline ]
    │
    ├──> [ Git Analyzer (GitPython) ] ──> Commits, Blame, Diffs, History
    │
    └──> [ Code Analyzer (AST) ]    ──> Functions, Classes, Imports, Usages, Tests
                 │
                 ▼
[ Skill Layer: CodeHistorySkill ] ──> Aggregates & Structures Evidence Payload
                 │
                 ▼
[ Agent Layer: CodeArchaeologistAgent ]
    │
    ├──> [ LLM Provider Abstraction ] (Gemini / OpenAI / Mock Fallback)
    │
    ▼
[ Evidence Grounded Archaeology Report ]
    ├── Facts (100% Verified from Git & AST)
    ├── Inferences (Reasonable conclusions)
    ├── Unknowns (Transparent gaps in evidence)
    └── Historical Timeline
```

## Core Components

### 1. Git Repository Analyzer (`backend/app/git_analyzer/`)
Built with `GitPython`, retrieves:
- Commit logs, hashes, timestamps, authors, commit messages.
- Line-by-line `git blame`.
- File revision history and git diffs between commits.

### 2. Source Code Analyzer (`backend/app/code_analyzer/`)
Uses language-specific AST engines:
- **Python**: Native `ast` module.
- **JavaScript / TypeScript**: Parser engine for ES modules, functions, classes, arrow functions.
- **Java**: Parser engine for classes, methods, imports.
- Usage correlation & unit test mapping (`*test*.py`, `*.spec.ts`, `*Test.java`).

### 3. Skill Layer: CodeHistorySkill (`backend/app/skills/`)
Aggregates deterministic outputs from Git & AST analyzers for a specific code element (file + function/class).

### 4. Agent & LLM Layer (`backend/app/agent/`)
- `LLMProvider`: Abstract interface for LLM backends (Gemini, OpenAI, or Mock heuristic engine).
- `CodeArchaeologistAgent`: Processes structured evidence and outputs a grounded Pydantic `ArchaeologyReport`.

### 5. Security Layer (`backend/app/security/`)
- Directory boundary checks to prevent path traversal (`/etc/passwd`, `C:\Windows`).
- Secret scrubbing to prevent key exposure in logs.
