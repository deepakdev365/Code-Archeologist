import os
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
from app.git_analyzer.analyzer import GitAnalyzer
from app.code_analyzer.analyzer import CodeAnalyzer
from app.code_analyzer.base_parser import CodeElement

class TargetElementMetadata(BaseModel):
    file_path: str
    element_name: str
    element_type: str = "function"
    line_start: int = 1
    line_end: int = 1
    code_snippet: Optional[str] = None
    docstring: Optional[str] = None
    parameters: List[str] = []

class EvidenceItem(BaseModel):
    source: str  # "git_commit", "git_blame", "ast_usage", "docstring", "unit_test"
    category: str
    description: str
    metadata: Dict[str, Any] = {}

class CodeHistoryResult(BaseModel):
    target: TargetElementMetadata
    history: List[Dict[str, Any]] = []
    commits: List[Dict[str, Any]] = []
    blame: List[Dict[str, Any]] = []
    usage: List[Dict[str, Any]] = []
    related_files: List[Dict[str, Any]] = []
    tests: List[Dict[str, Any]] = []
    evidence: List[EvidenceItem] = []

class CodeHistorySkill:
    """
    CodeHistorySkill collects and organizes deterministic evidence about a target code element.
    Aggregates Git commits, blame, AST definitions, call usages, imports, and unit test references.
    """

    @classmethod
    def run(
        cls,
        repo_path: str,
        file_path: str,
        element_name: Optional[str] = None,
        line_number: Optional[int] = None
    ) -> CodeHistoryResult:
        """
        Execute CodeHistorySkill to collect structured repository evidence.
        """
        if not GitAnalyzer.is_valid_repo(repo_path):
            raise ValueError(f"Invalid repository path: '{repo_path}'")

        full_file_path = os.path.join(repo_path, file_path) if not os.path.isabs(file_path) else file_path
        rel_file_path = os.path.relpath(full_file_path, repo_path).replace("\\", "/")

        # Step 1: Deterministic Source Code Analysis
        parse_result = CodeAnalyzer.parse_file(full_file_path)
        discovered_elements = parse_result.elements
        target_element: Optional[CodeElement] = None

        if element_name:
            for elem in discovered_elements:
                if elem.name == element_name:
                    target_element = elem
                    break

        if not target_element and line_number and discovered_elements:
            for elem in discovered_elements:
                if elem.line_start <= line_number <= elem.line_end:
                    target_element = elem
                    break

        # Fallback to whole file if element not explicitly matched
        if target_element:
            target_meta = TargetElementMetadata(
                file_path=rel_file_path,
                element_name=target_element.name,
                element_type=target_element.element_type.value,
                line_start=target_element.line_start,
                line_end=target_element.line_end,
                code_snippet=target_element.code_snippet,
                docstring=target_element.docstring,
                parameters=target_element.parameters
            )
        else:
            total_lines = 1
            if os.path.exists(full_file_path):
                with open(full_file_path, "r", encoding="utf-8", errors="replace") as f:
                    total_lines = max(1, len(f.readlines()))

            target_meta = TargetElementMetadata(
                file_path=rel_file_path,
                element_name=element_name or os.path.basename(rel_file_path),
                element_type="file",
                line_start=1,
                line_end=total_lines,
                code_snippet=None,
                docstring=None,
                parameters=[]
            )

        # Step 2: Git History & Blame
        try:
            file_history = GitAnalyzer.get_file_history(repo_path, rel_file_path, limit=20)
            blame_entries = GitAnalyzer.get_blame(
                repo_path,
                rel_file_path,
                start_line=target_meta.line_start,
                end_line=target_meta.line_end
            )
        except (FileNotFoundError, Exception):
            file_history = []
            blame_entries = []

        # Retrieve commit diffs for top commits touching this file
        commits_with_diffs = []
        for c in file_history[:5]:
            try:
                diffs = GitAnalyzer.get_commit_diff(repo_path, c["hash"])
                c_copy = dict(c)
                c_copy["diffs"] = diffs
                commits_with_diffs.append(c_copy)
            except Exception:
                commits_with_diffs.append(c)

        # Step 3: Call Usages & Related Tests
        elem_search_name = target_meta.element_name if target_meta.element_type != "file" else os.path.splitext(os.path.basename(rel_file_path))[0]
        usages = CodeAnalyzer.find_usages(repo_path, elem_search_name, target_file=full_file_path)
        tests = CodeAnalyzer.find_related_tests(repo_path, elem_search_name, rel_file_path)

        # Related files from imports
        related_files = []
        for imp in parse_result.imports:
            related_files.append({
                "module": imp.module,
                "imported_names": imp.imported_names
            })

        # Step 4: Extract Grounded Evidence Items
        evidence_list: List[EvidenceItem] = []

        if file_history:
            top_commit = file_history[0]
            evidence_list.append(EvidenceItem(
                source="git_commit",
                category="creation_or_modification",
                description=f"Touched in commit {top_commit['short_hash']} by {top_commit['author']} on {top_commit['date'][:10]}: '{top_commit['summary']}'",
                metadata={"commit_hash": top_commit["hash"], "author": top_commit["author"], "message": top_commit["message"]}
            ))

        if blame_entries:
            unique_authors = set(b["author"] for b in blame_entries)
            evidence_list.append(EvidenceItem(
                source="git_blame",
                category="authorship",
                description=f"Lines {target_meta.line_start}-{target_meta.line_end} authored by: {', '.join(unique_authors)}",
                metadata={"authors": list(unique_authors), "line_range": [target_meta.line_start, target_meta.line_end]}
            ))

        if target_meta.docstring:
            evidence_list.append(EvidenceItem(
                source="docstring",
                category="documentation",
                description=f"Docstring: '{target_meta.docstring.strip()}'",
                metadata={"docstring": target_meta.docstring}
            ))

        if usages:
            evidence_list.append(EvidenceItem(
                source="ast_usage",
                category="usage",
                description=f"Referenced in {len(usages)} location(s) across the repository (e.g. {usages[0]['file_path']}:L{usages[0]['line_number']})",
                metadata={"usage_count": len(usages), "sample_file": usages[0]["file_path"]}
            ))

        if tests:
            test_files = [t["file_path"] for t in tests]
            evidence_list.append(EvidenceItem(
                source="unit_test",
                category="testing",
                description=f"Covered by test suite(s): {', '.join(test_files)}",
                metadata={"test_files": test_files}
            ))

        return CodeHistoryResult(
            target=target_meta,
            history=file_history,
            commits=commits_with_diffs,
            blame=blame_entries,
            usage=usages,
            related_files=related_files,
            tests=tests,
            evidence=evidence_list
        )
