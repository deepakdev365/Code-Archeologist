import os
import re
from typing import List, Dict, Any, Optional
from app.code_analyzer.base_parser import BaseCodeParser, ParseResult, CodeElement
from app.code_analyzer.python_parser import PythonParser
from app.code_analyzer.js_ts_parser import JSTSParser
from app.code_analyzer.java_parser import JavaParser

class CodeAnalyzer:
    """Master Source Code Analyzer managing multi-language AST parsers."""

    PARSERS: Dict[str, BaseCodeParser] = {
        ".py": PythonParser(),
        ".js": JSTSParser(),
        ".jsx": JSTSParser(),
        ".ts": JSTSParser(),
        ".tsx": JSTSParser(),
        ".java": JavaParser()
    }

    @classmethod
    def parse_file(cls, file_path: str, code_content: Optional[str] = None) -> ParseResult:
        """Parse source file using appropriate language parser."""
        ext = os.path.splitext(file_path)[1].lower()
        parser = cls.PARSERS.get(ext)

        if not parser:
            return ParseResult(
                file_path=file_path,
                language="unsupported",
                syntax_valid=False,
                error_message=f"No parser available for extension '{ext}'"
            )

        if code_content is None:
            if not os.path.exists(file_path):
                return ParseResult(
                    file_path=file_path,
                    language="unknown",
                    syntax_valid=False,
                    error_message=f"File not found: '{file_path}'"
                )
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                code_content = f.read()

        return parser.parse(code_content, file_path)

    @classmethod
    def discover_elements(cls, file_path: str, code_content: Optional[str] = None) -> List[CodeElement]:
        """Convenience method to retrieve discovered functions, methods, and classes."""
        result = cls.parse_file(file_path, code_content)
        return result.elements

    @classmethod
    def find_usages(cls, repo_path: str, element_name: str, target_file: Optional[str] = None) -> List[Dict[str, Any]]:
        """Search the repository for call references or usages of an element."""
        usages = []
        element_regex = re.compile(r'\b' + re.escape(element_name) + r'\b')

        target_norm = os.path.normpath(target_file) if target_file else None

        for root, _, files in os.walk(repo_path):
            # Skip hidden folders, node_modules, .git, venv
            if any(part.startswith('.') or part in ('node_modules', 'venv', '__pycache__', 'dist', 'build') for part in root.split(os.sep)):
                continue

            for file in files:
                ext = os.path.splitext(file)[1].lower()
                if ext in cls.PARSERS:
                    full_path = os.path.join(root, file)
                    rel_path = os.path.relpath(full_path, repo_path).replace("\\", "/")

                    if target_norm and os.path.normpath(full_path) == target_norm:
                        # Skip self definition in target file unless it's a separate call line
                        continue

                    try:
                        with open(full_path, 'r', encoding='utf-8', errors='replace') as f:
                            for idx, line in enumerate(f, start=1):
                                if element_regex.search(line):
                                    usages.append({
                                        "file_path": rel_path,
                                        "line_number": idx,
                                        "line_content": line.strip()
                                    })
                    except Exception:
                        pass

        return usages

    @classmethod
    def find_related_tests(cls, repo_path: str, element_name: str, file_path: str) -> List[Dict[str, Any]]:
        """Identify test files related to the element or module."""
        related_tests = []
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        element_regex = re.compile(r'\b' + re.escape(element_name) + r'\b')

        test_file_patterns = [
            f"test_{base_name}", f"{base_name}_test", f"{base_name}.test", f"{base_name}.spec",
            f"{base_name}Test", "test"
        ]

        for root, _, files in os.walk(repo_path):
            if any(part.startswith('.') or part in ('node_modules', 'venv', '__pycache__') for part in root.split(os.sep)):
                continue

            for file in files:
                rel_path = os.path.relpath(os.path.join(root, file), repo_path).replace("\\", "/")
                is_test_file = "test" in rel_path.lower() or "spec" in rel_path.lower()

                if is_test_file:
                    full_path = os.path.join(root, file)
                    try:
                        with open(full_path, 'r', encoding='utf-8', errors='replace') as f:
                            content = f.read()
                            matches = element_regex.findall(content)
                            if matches or base_name.lower() in file.lower():
                                related_tests.append({
                                    "file_path": rel_path,
                                    "references_element": bool(matches),
                                    "references_count": len(matches)
                                })
                    except Exception:
                        pass

        return related_tests
