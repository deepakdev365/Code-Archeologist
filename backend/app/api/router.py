import os
from typing import Optional, List
from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel

from app.git_analyzer.analyzer import GitAnalyzer
from app.code_analyzer.analyzer import CodeAnalyzer
from app.agent.agent import CodeArchaeologistAgent
from app.github.github_manager import GitHubManager

api_router = APIRouter(prefix="/api")

# Pydantic Request / Response Models
class RepoRegisterRequest(BaseModel):
    path_or_url: str

class RepoRegisterResponse(BaseModel):
    repo_path: str
    repo_name: str
    current_branch: str
    commit_count: int
    is_github: bool
    files: List[str]

class ElementDiscoveryRequest(BaseModel):
    repo_path: str
    file_path: str

class ArchaeologyAnalyzeRequest(BaseModel):
    repo_path: str
    file_path: str
    element_name: Optional[str] = None
    line_number: Optional[int] = None


@api_router.post("/repos/register", response_model=RepoRegisterResponse)
def register_repository(payload: RepoRegisterRequest):
    """Register and load a local Git repository or public GitHub URL."""
    target_input = payload.path_or_url.strip()
    is_github = False
    repo_path = target_input

    if GitHubManager.is_github_url(target_input):
        try:
            gh_res = GitHubManager.clone_or_get_repo(target_input)
            repo_path = gh_res["clone_path"]
            is_github = True
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"GitHub Clone Error: {str(e)}")
    else:
        if not GitAnalyzer.is_valid_repo(repo_path):
            raise HTTPException(status_code=400, detail=f"Invalid local Git repository path: '{repo_path}'")

    repo_path = os.path.abspath(repo_path)

    try:
        info = GitAnalyzer.get_repo_info(repo_path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read repository metadata: {str(e)}")

    # Collect source code files
    files_list = []
    for root, dirs, filenames in os.walk(repo_path):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('node_modules', 'venv', '__pycache__', 'dist', 'build', '.tmp_repos')]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext in ('.py', '.js', '.jsx', '.ts', '.tsx', '.java', '.md', '.json', '.html', '.css', '.txt'):
                full_path = os.path.join(root, fn)
                rel_path = os.path.relpath(full_path, repo_path).replace("\\", "/")
                files_list.append(rel_path)

    return RepoRegisterResponse(
        repo_path=info["path"],
        repo_name=info["name"],
        current_branch=info["current_branch"],
        commit_count=info["commit_count"],
        is_github=is_github,
        files=sorted(files_list)
    )


@api_router.get("/repos/info")
def get_repository_info(repo_path: str = Query(...)):
    """Retrieve Git info for specified repository path."""
    abs_path = os.path.abspath(repo_path)
    if not GitAnalyzer.is_valid_repo(abs_path):
        raise HTTPException(status_code=400, detail=f"Invalid Git repository: '{repo_path}'")
    return GitAnalyzer.get_repo_info(abs_path)


@api_router.get("/repos/files")
def list_repository_files(repo_path: str = Query(...)):
    """List source code files in repository."""
    abs_path = os.path.abspath(repo_path)
    if not os.path.exists(abs_path):
        raise HTTPException(status_code=400, detail=f"Repository path does not exist: '{repo_path}'")

    files_list = []
    for root, dirs, filenames in os.walk(abs_path):
        dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('node_modules', 'venv', '__pycache__', 'dist', 'build', '.tmp_repos')]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext in ('.py', '.js', '.jsx', '.ts', '.tsx', '.java', '.md', '.json', '.html', '.css', '.txt'):
                full_path = os.path.join(root, fn)
                rel_path = os.path.relpath(full_path, abs_path).replace("\\", "/")
                files_list.append(rel_path)

    return {"repo_path": abs_path, "files": sorted(files_list)}



@api_router.get("/repos/file-content")
def get_file_content(repo_path: str = Query(...), file_path: str = Query(...)):
    """Retrieve raw file content for code inspection."""
    full_path = os.path.join(repo_path, file_path) if not os.path.isabs(file_path) else file_path

    # Security check: path traversal defense
    abs_repo = os.path.abspath(repo_path)
    abs_file = os.path.abspath(full_path)
    if not abs_file.startswith(abs_repo):
        raise HTTPException(status_code=403, detail="Forbidden: Path traversal attempt detected.")

    if not os.path.exists(abs_file):
        raise HTTPException(status_code=444, detail=f"File not found: '{file_path}'")

    try:
        with open(abs_file, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
        return {
            "repo_path": repo_path,
            "file_path": file_path,
            "content": content,
            "line_count": len(content.splitlines())
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading file content: {str(e)}")


@api_router.get("/repos/history")
def get_commit_history(repo_path: str = Query(...), file_path: Optional[str] = Query(None), limit: int = Query(50)):
    """Retrieve commit history for repository or specific file."""
    if not GitAnalyzer.is_valid_repo(repo_path):
        raise HTTPException(status_code=400, detail=f"Invalid Git repository: '{repo_path}'")

    commits = GitAnalyzer.get_recent_commits(repo_path, limit=limit, file_path=file_path)
    return {"repo_path": repo_path, "file_path": file_path, "commits": commits}


@api_router.post("/repos/elements")
def discover_code_elements(payload: ElementDiscoveryRequest):
    """Discover functions, methods, and classes in a source code file."""
    full_path = os.path.join(payload.repo_path, payload.file_path) if not os.path.isabs(payload.file_path) else payload.file_path

    if not os.path.exists(full_path):
        raise HTTPException(status_code=404, detail=f"File not found: '{payload.file_path}'")

    parse_result = CodeAnalyzer.parse_file(full_path)
    return {
        "file_path": payload.file_path,
        "language": parse_result.language,
        "syntax_valid": parse_result.syntax_valid,
        "error_message": parse_result.error_message,
        "elements": [e.model_dump() for e in parse_result.elements],
        "imports": [i.model_dump() for i in parse_result.imports]
    }


@api_router.post("/archaeology/analyze")
def run_archaeology_investigation(payload: ArchaeologyAnalyzeRequest):
    """Execute evidence-grounded Code Archaeology analysis."""
    if not GitAnalyzer.is_valid_repo(payload.repo_path):
        raise HTTPException(status_code=400, detail=f"Invalid repository path: '{payload.repo_path}'")

    try:
        agent = CodeArchaeologistAgent()
        report = agent.investigate(
            repo_path=payload.repo_path,
            file_path=payload.file_path,
            element_name=payload.element_name,
            line_number=payload.line_number
        )
        return report.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Archaeology investigation error: {str(e)}")
