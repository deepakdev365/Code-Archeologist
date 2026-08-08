# Code Archeologist

> **Tagline:** "Understand why the code exists before you change it."

Code Archeologist is an AI-powered developer productivity tool that investigates Git repositories, commit histories, Git blame, source code ASTs, imports, function calls, and test suites to explain **why code exists** with **grounded evidence**.

---

## The Problem
When joining a legacy codebase or inspecting unfamiliar functions, developers often ask:
* Why was this edge case added?
* What bug or requirement prompted this class?
* Can I safely delete or modify this validation?

Traditional tools show *what* code does (AST/syntax) or *who* touched it last (`git blame`), but lack evidence-grounded synthesis to explain *why* it was built.

---

## Solution & Architecture
Code Archeologist combines **deterministic repository analysis** (Git history, blame, diffs, AST parsing) with an **AI Archaeology Agent** that synthesizes evidence into structured reports:
1. **Facts**: Directly verified commit hashes, messages, authors, line blames, AST definitions, call usages, and test files.
2. **Inferences**: Reasonable conclusions derived exclusively from facts.
3. **Unknowns**: Transparent acknowledgment of unrecorded requirements or missing context.

---

## Quick Start

### Backend Setup (FastAPI + Python)
```bash
cd backend
python -m venv venv
# On Windows:
.\venv\Scripts\activate
# On Linux/macOS:
# source venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup (React + TypeScript)
```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## Key Features
- **Git Analysis**: Retrieve commits, file history, line blame, and diffs.
- **AST Code Parser**: Support for Python, JavaScript/TypeScript, and Java functions, classes, imports, and test connections.
- **CodeHistorySkill**: Aggregates structured evidence for targeted code elements.
- **CodeArchaeologistAgent**: Grounded reasoning engine separating Facts, Inferences, and Unknowns.
- **Interactive Historical Timeline**: Step-by-step visual history of code changes over time.
- **Public GitHub Sandbox**: Clone and analyze public GitHub repos securely.
