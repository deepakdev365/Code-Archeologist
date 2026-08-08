# Product Requirements Document (PRD) — Code Archeologist

> **Tagline:** *"Understand why the code exists before you change it."*

---

## 1. Executive Summary
Code Archeologist is an AI-powered developer productivity tool that investigates Git history, commit messages, line blame, AST definitions, call usages, and unit tests to provide **evidence-grounded explanations** for unfamiliar or legacy code.

---

## 2. Target Audience & Problem Statement

### Target Users
- Software Engineers joining new teams or legacy codebases.
- Maintainers reviewing complex pull requests.
- Technical Leads performing architectural audits.

### Problem
Developers waste hours attempting to deduce why legacy edge cases, validation functions, or structural choices exist. Existing tools show *what* code does (syntax) or *who* edited it (`git blame`), but fail to explain *why* it was introduced.

---

## 3. User Stories & Acceptance Criteria

### User Story 1: Local Repository Investigation
**As a** developer working on a local codebase,  
**I want to** load my local Git repository directory,  
**So that** I can select any file or function and investigate its purpose.

#### Acceptance Criteria
- [x] Given a valid local directory path, the application loads repository metadata (branch, commit count, file list).
- [x] Handles invalid paths gracefully with user-friendly error notifications.
- [x] Renders a searchable file browser displaying source code files.

### User Story 2: Public GitHub Repository Analysis
**As a** developer auditing an open-source project,  
**I want to** provide a public GitHub HTTPS URL,  
**So that** Code Archeologist automatically clones and analyzes the repository in a secure sandbox.

#### Acceptance Criteria
- [x] Accepts GitHub HTTPS URLs (`https://github.com/user/repo`).
- [x] Performs shallow clones into `.tmp_repos` sandbox directory.
- [x] Validates URL format and handles clone errors gracefully.

### User Story 3: AST Code Element Discovery
**As a** developer reviewing a large source file,  
**I want to** pick specific functions, methods, or classes from a selector dropdown,  
**So that** the analysis targets the exact line range of interest.

#### Acceptance Criteria
- [x] Python AST parser identifies classes, functions, methods, docstrings, and parameters.
- [x] JavaScript/TypeScript AST parser identifies ES classes, functions, arrow functions, and methods.
- [x] Highlights selected element line ranges in the code inspector viewer.

### User Story 4: Grounded Evidence & Reasoning
**As a** developer making architectural decisions,  
**I want** explanations grounded strictly in verified repository facts,  
**So that** I am never misled by AI hallucinations.

#### Acceptance Criteria
- [x] Strictly separates **FACTS** (verified Git commits, blame, AST definitions, usages, tests), **INFERENCES**, and **UNKNOWNS**.
- [x] Every inference links back to supporting fact IDs.
- [x] Explicitly states "Insufficient evidence" when commit history or context is missing.

### User Story 5: Historical Commit Timeline
**As a** developer tracing code evolution,  
**I want to** view a chronological timeline of commits touching the selected code,  
**So that** I can see how requirements changed over time.

#### Acceptance Criteria
- [x] Displays a step-by-step visual commit timeline with dates, short hashes, authors, and commit messages.

---

## 4. Non-Functional Requirements (NFRs)

- **Performance**: Repository registration completes in < 3 seconds; archaeology reports generate in < 2 seconds in mock offline mode.
- **Offline Capability**: 100% functional without external API keys via `MockFallbackProvider`.
- **Security**: Validates file paths (`SecuritySanitizer`) to prevent path traversal; redacts API keys and GitHub tokens.
- **Reliability**: Comprehensive test suite (unit, skill, agent, security, API, E2E) with green CI/CD pipeline.
