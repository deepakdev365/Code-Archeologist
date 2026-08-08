# Task Breakdown & Execution Plan — Code Archeologist

This document outlines the structured task breakdown and plan executed by the AI coding agent for the **Code Archeologist** project.

---

## 🗺️ Architectural Phase Breakdown

### Phase 1 — Project Foundation
- Establish clean monorepo structure (`backend/`, `frontend/`, `tests/`, `docs/`, `.github/workflows/`).
- Create environment configs (`.gitignore`, `.env.example`, `requirements.txt`, `pyproject.toml`, `package.json`).
- Write core system documentation (`README.md`, `ARCHITECTURE.md`, `AGENTS.md`, `AGENTS_AND_SKILLS.md`, `PRD.md`).

### Phase 2 — Git Repository Analyzer
- Implement `GitAnalyzer` ([analyzer.py](file:///f:/Code%20Archeologist/backend/app/git_analyzer/analyzer.py)) using `GitPython`.
- Methods for metadata, commit logs, file history, line blame, and commit diffs.

### Phase 3 — Source Code Analyzer
- Implement multi-language AST parser engine ([analyzer.py](file:///f:/Code%20Archeologist/backend/app/code_analyzer/analyzer.py)):
  - Python parser (`PythonParser` via native `ast`).
  - JavaScript/TypeScript parser (`JSTSParser` via `node_js_parser.js`).
  - Java parser (`JavaParser`).
- Implement symbol call reference locator (`find_usages`) and test file detector (`find_related_tests`).

### Phase 4 — Code History / Context Skill
- Implement custom skill `CodeHistorySkill` ([code_history.py](file:///f:/Code%20Archeologist/backend/app/skills/code_history.py)).
- Aggregates deterministic repository evidence into a structured `CodeHistoryResult` model.

### Phase 5 & 6 — Custom Code Archaeologist Agent & Evidence Model
- Implement `CodeArchaeologistAgent` ([agent.py](file:///f:/Code%20Archeologist/backend/app/agent/agent.py)) and provider-agnostic `LLMProvider` ([llm_provider.py](file:///f:/Code%20Archeologist/backend/app/agent/llm_provider.py)).
- Enforce evidence grounding model separating FACTS, INFERENCES, and UNKNOWNS.
- Implement `MockFallbackProvider` for 100% offline functionality.

### Phase 7 — AI Analysis REST API
- Implement FastAPI REST endpoints ([router.py](file:///f:/Code%20Archeologist/backend/app/api/router.py)) for repository registration, file inspection, element discovery, and archaeology investigation.

### Phase 8 & 10 — Developer UI & Interactive Timeline
- Build React TypeScript IDE UI ([App.tsx](file:///f:/Code%20Archeologist/frontend/src/App.tsx)):
  - `RepoHeader`, `FileBrowser`, `CodeViewer`, `TimelineView` (Phase 10), `EvidencePanel`.

### Phase 9 — Public GitHub Repository Support
- Implement `GitHubManager` ([github_manager.py](file:///f:/Code%20Archeologist/backend/app/github/github_manager.py)) to safely clone public GitHub HTTPS repositories into `.tmp_repos`.

### Phase 11 & 12 — Comprehensive Testing & Security
- Implement `SecuritySanitizer` ([security.py](file:///f:/Code%20Archeologist/backend/app/security/security.py)) for path traversal defense and secret redactor.
- Write 27 automated unit, skill, agent, API, security, and E2E integration tests ([tests/](file:///f:/Code%20Archeologist/tests)).

### Phase 13, 14 & 15 — CI/CD, Documentation & Playwright E2E
- Implement `.github/workflows/ci.yml` running Pytest, Frontend build, Playwright E2E tests, and uploading Playwright report artifact.
