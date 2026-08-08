# Code Archeologist 🏛️

> **Tagline:** *"Understand why the code exists before you change it."*

**Code Archeologist** is an AI-powered developer productivity tool designed for understanding legacy, complex, or unfamiliar codebases. Instead of giving generic code explanations or guessing historical context, Code Archeologist investigates Git history, commit messages, line blame, AST definitions, call usages, and unit tests to generate **evidence-grounded explanations**.

---

## 🌟 Key Differentiator
**"Don't just explain the code. Show why you believe the explanation."**

Every conclusion in Code Archeologist is traceable to repository facts:
- **FACT**: Directly verified from Git commits, blame, AST definitions, call usages, and unit tests.
- **INFERENCE**: Reasonable conclusions derived strictly from verified facts.
- **UNKNOWN**: Explicit acknowledgment of unrecorded business requirements or missing context.

---

## 🚀 Features

- 📜 **Git Repository Analyzer**: Retrieves commit histories, line blame, author timelines, and commit diffs using GitPython.
- 🔍 **Multi-Language AST Code Analyzer**: Native AST parsing for Python (`ast` module), JavaScript/TypeScript (Node AST parser engine), and Java (class/method extractor).
- 🧩 **CodeHistorySkill**: Custom skill aggregating structured evidence payloads (Git + AST + Usages + Tests).
- 🤖 **CodeArchaeologistAgent**: Custom agent interpreting structured evidence without hallucinating repository history.
- ⚡ **Provider-Agnostic AI**: Supports Google Gemini, OpenAI, or a **100% deterministic mock fallback** so the tool runs fully offline without API keys.
- 🌐 **Public GitHub Repository Sandbox**: Clone and analyze any public GitHub HTTPS repository safely.
- ⏳ **Interactive Historical Timeline**: Step-by-step visual timeline of commits touching target code elements over time.
- 🛡️ **Security Built-In**: Path traversal protection (`SecuritySanitizer`), secret scrubbing, and prompt injection defense.

---

## 🛠️ Technology Stack

- **Backend**: Python 3.11, FastAPI, GitPython, Pydantic v2, pytest.
- **AST Parsing**: Native Python `ast`, Node.js AST parser script (`node_js_parser.js`), Java regex parser.
- **Frontend**: React 18, TypeScript, Vite, Lucide React Icons.
- **CI/CD**: GitHub Actions (`.github/workflows/ci.yml`).

---

## 📁 Repository Structure

```
Code-Archeologist/
├── backend/
│   ├── app/
│   │   ├── agent/                      # CodeArchaeologistAgent & LLM Providers (Gemini, OpenAI, Mock)
│   │   ├── api/                        # FastAPI REST Endpoints
│   │   ├── code_analyzer/              # Multi-Language AST Parsers (Python, JS/TS, Java)
│   │   ├── git_analyzer/               # GitPython wrapper (commits, blame, diffs)
│   │   ├── github/                     # Public GitHub cloning sandbox manager
│   │   ├── security/                   # Path traversal protection & secret redactor
│   │   ├── skills/                     # CodeHistorySkill (evidence aggregator)
│   │   ├── config.py
│   │   └── main.py
│   ├── pyproject.toml
│   └── requirements.txt
├── frontend/                           # React + TypeScript + Vite UI
│   ├── src/
│   │   ├── components/                 # RepoHeader, FileBrowser, CodeViewer, EvidencePanel, TimelineView
│   │   ├── api.ts
│   │   ├── types.ts
│   │   ├── App.tsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.ts
├── tests/                              # Pytest Test Suite (Unit, Skill, Agent, Security, E2E)
│   ├── test_agent.py
│   ├── test_api.py
│   ├── test_code_analyzer.py
│   ├── test_e2e.py
│   ├── test_foundation.py
│   ├── test_git_analyzer.py
│   ├── test_security.py
│   └── test_skills.py
├── .github/workflows/
│   └── ci.yml                          # GitHub Actions CI Workflow
├── ARCHITECTURE.md                     # Deep technical architecture details
├── AGENTS.md                           # AI Agent coding guidelines
├── AGENTS_AND_SKILLS.md                # Specifications for CodeArchaeologistAgent & CodeHistorySkill
├── .env.example                        # Environment configuration template
└── README.md
```

---

## 💻 How to Run Locally

### 1. Prerequisites
- Python >= 3.9
- Node.js >= 18

### 2. Backend Setup (FastAPI)
```bash
# Clone the repository
git clone https://github.com/deepakdev365/Code-Archeologist.git
cd Code-Archeologist

# Create and activate virtual environment (Recommended)
python -m venv venv
# On Windows: .\venv\Scripts\activate
# On Linux/macOS: source venv/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Start FastAPI backend server
python -m uvicorn app.main:app --app-dir backend --reload --port 8000
```
Backend API interactive docs will be available at `http://127.0.0.1:8000/docs`.

### 3. Frontend Setup (React + TypeScript)
```bash
# In a new terminal window:
cd Code-Archeologist/frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.



---

## 🔑 Environment Variables Configuration

Copy `.env.example` to `.env`:
```env
HOST=127.0.0.1
PORT=8000
ENVIRONMENT=development

# AI Provider Selection: 'mock' (default offline mode), 'gemini', or 'openai'
AI_PROVIDER=mock

# Optional API Keys (Leave empty to run deterministic mock engine)
GEMINI_API_KEY=
OPENAI_API_KEY=

SANDBOX_DIR=.tmp_repos
```

---

## 🚢 Production Deployment

### Option A: Docker Deployment (Recommended & Turnkey)
You can build and run the entire application using Docker:

```bash
# Build and start with Docker Compose
docker compose up -d

# Access the application at http://localhost:8000
```

### Option B: Render.com / Railway (Free Cloud Deployment)
1. Push your code to GitHub (`https://github.com/deepakdev365/Code-Archeologist`).
2. Log into **Render.com** or **Railway.app**.
3. Create a **New Web Service** and select your GitHub repository.
4. Set:
   - **Environment**: Python
   - **Build Command**: `pip install -r backend/requirements.txt && cd frontend && npm install && npm run build`
   - **Start Command**: `uvicorn app.main:app --app-dir backend --host 0.0.0.0 --port $PORT`
5. Click **Deploy**.

---

## 🧪 Testing & Verification


Run the full pytest suite (27 automated tests covering Git analyzer, AST parser, skills, agent reasoning, security, REST API, and End-to-End integration):
```bash
python -m pytest tests/
```

Run frontend build check:
```bash
cd frontend
npm run build
```

---

## 🛡️ CI/CD Pipeline
GitHub Actions workflow `.github/workflows/ci.yml` automatically:
1. Checks out repository.
2. Installs Python dependencies and runs `pytest tests/`.
3. Installs Node dependencies and builds frontend TypeScript bundle (`npm run build`).

---

## 🔮 Limitations & Future Improvements
- **Languages**: Strong AST support for Python, JS/TS, and Java. Additional language parsers (Go, C++, Rust) can be plugged into `BaseCodeParser`.
- **Private Repos**: Current MVP focuses on public GitHub URLs and local directories; OAuth-based private repo access can be added in future releases.
