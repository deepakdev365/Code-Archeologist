# System Architecture - Code Archeologist

"Understand why the code exists before you change it."

---

## 1. High-Level System Architecture

Code Archeologist strictly separates **deterministic evidence extraction** from **AI reasoning & interpretation**.

```
┌─────────────────────────────────────────────────────────────────────────┐
│                           React + TypeScript UI                         │
│   (Repo Header, File Explorer, Code Inspector, Evidence Panel, Timeline)│
└─────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼ (REST API / JSON)
┌─────────────────────────────────────────────────────────────────────────┐
│                             FastAPI REST API                            │
│                     (backend/app/api/router.py)                         │
└─────────────────────────────────────────────────────────────────────────┘
                                     │
        ┌────────────────────────────┴────────────────────────────┐
        ▼                                                         ▼
┌───────────────────────────────┐               ┌────────────────────────────────┐
│      GitHub Manager           │               │     Security Sanitizer         │
│(Public sandbox clone manager) │               │(Path containment & key redaction)│
└───────────────────────────────┘               └────────────────────────────────┘
        │                                                         │
        └────────────────────────────┬────────────────────────────┘
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│               Deterministic Repository Analysis Pipeline                │
│                                                                         │
│   ┌──────────────────────────────┐     ┌────────────────────────────┐   │
│   │     Git Analyzer             │     │      Code Analyzer         │   │
│   │ (GitPython: commits, blame,  │     │(AST: Py, JS/TS, Java elements,│   │
│   │        diffs, history)       │     │   usages, test references) │   │
│   └──────────────────────────────┘     └────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    Skill Layer: CodeHistorySkill                        │
│             (Aggregates structured repository evidence payload)         │
└─────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                  Agent Layer: CodeArchaeologistAgent                    │
│                                                                         │
│   ┌─────────────────────────────────────────────────────────────────┐   │
│   │                 LLM Provider Abstraction                        │   │
│   │   ├── Google Gemini Provider                                    │   │
│   │   ├── OpenAI Provider                                           │   │
│   │   └── Mock Fallback Provider (Deterministic Heuristic Engine)   │   │
│   └─────────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────────┘
                                     │
                                     ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      Structured Archaeology Report                      │
│   ├── Facts (Verified Git commits, blame, AST definitions, tests)       │
│   ├── Inferences (Derived claims linked to fact IDs)                    │
│   ├── Unknowns (Explicit gaps in evidence)                              │
│   ├── Historical Commit Timeline                                        │
│   └── Confidence Level Badge                                            │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Component Deep Dive

### 2.1 Git Analyzer (`backend/app/git_analyzer/analyzer.py`)
Encapsulates GitPython. Key functions:
- `get_repo_info`: Repo name, branch, commit count, clean/dirty state.
- `get_recent_commits`: Commit log with pagination and path filtering.
- `get_blame`: Line-by-line blame containing author, date, commit hash, and line content.
- `get_commit_diff`: File patches and diff text for specified commits.

### 2.2 Source Code Analyzer (`backend/app/code_analyzer/`)
Multi-language AST parser abstraction:
- `PythonParser`: Native Python `ast` visitor extracting classes, methods, parameters, return type hints, docstrings, and imports.
- `JSTSParser`: Node-powered AST analyzer (`node_js_parser.js`) extracting functions, arrow functions, ES classes, methods, imports, and exports.
- `JavaParser`: Java class, method, annotation, and import parser.
- `find_usages`: Cross-file symbol call reference locator.
- `find_related_tests`: Discovers unit test suites (`test_*.py`, `*.spec.ts`, `*Test.java`).

### 2.3 CodeHistorySkill (`backend/app/skills/code_history.py`)
Custom skill that coordinates `GitAnalyzer` and `CodeAnalyzer`. Returns structured `CodeHistoryResult` containing:
- `target`: File, element name, line range, snippet, docstring, parameters.
- `history`: File commit history.
- `blame`: Line blame entries.
- `usage`: Call invocation list.
- `tests`: Related unit test files.
- `evidence`: Categorized evidence items.

### 2.4 CodeArchaeologistAgent & LLM Providers (`backend/app/agent/`)
- `CodeArchaeologistAgent`: Entry point executing `CodeHistorySkill.run` and delegating to `LLMProvider`.
- `MockFallbackProvider`: Evaluates `CodeHistoryResult` evidence and generates grounded `ArchaeologyReport` without API keys.
- `RealLLMProvider`: Sends JSON evidence payload to Gemini or OpenAI with strict prompt guardrails separating Facts, Inferences, and Unknowns.

---

## 3. Security Architecture (`backend/app/security/`)
- **Path Traversal Containment**: `SecuritySanitizer.validate_path_containment` ensures all file access requests remain strictly inside the repository root.
- **Secret Scrubbing**: `redact_secrets` strips API keys and GitHub tokens before logging or sending prompts to LLM providers.
