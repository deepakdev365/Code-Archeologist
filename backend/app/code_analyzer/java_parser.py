import re
from typing import List, Optional
from app.code_analyzer.base_parser import BaseCodeParser, ParseResult, CodeElement, ElementType, ImportElement

class JavaParser(BaseCodeParser):
    """Java source code parser."""

    def parse(self, code_content: str, file_path: str) -> ParseResult:
        lines = code_content.splitlines()
        elements: List[CodeElement] = []
        imports: List[ImportElement] = []

        current_class: Optional[str] = None

        # Regex patterns for Java
        import_pattern = re.compile(r'^\s*import\s+(?:static\s+)?([a-zA-Z0-9_.]+);')
        class_pattern = re.compile(r'^\s*(?:public|protected|private|static)?\s*class\s+([A-Za-z0-9_]+)(?:\s+extends\s+([A-Za-z0-9_]+))?')
        method_pattern = re.compile(r'^\s*(?:public|protected|private|static|final|native|synchronized|abstract|\s)*\s+([A-Za-z0-9_<>?,\s]+)\s+([A-Za-z0-9_]+)\s*\(([^)]*)\)\s*(?:throws\s+[A-Za-z0-9_,\s]+)?\s*\{?')

        for idx, line in enumerate(lines, start=1):
            trimmed = line.strip()

            # Import statement
            imp_match = import_pattern.match(trimmed)
            if imp_match:
                full_import = imp_match.group(1)
                parts = full_import.rsplit('.', 1)
                imports.append(ImportElement(
                    module=parts[0] if len(parts) > 1 else full_import,
                    imported_names=[parts[1]] if len(parts) > 1 else []
                ))
                continue

            # Class definition
            cls_match = class_pattern.match(trimmed)
            if cls_match:
                class_name = cls_match.group(1)
                current_class = class_name
                extends_class = cls_match.group(2)
                end_line = self._estimate_end_line(lines, idx - 1)
                snippet = "\n".join(lines[idx - 1 : end_line])

                elements.append(CodeElement(
                    name=class_name,
                    element_type=ElementType.CLASS,
                    line_start=idx,
                    line_end=end_line,
                    parameters=[extends_class] if extends_class else [],
                    code_snippet=snippet,
                    metadata={"extends": extends_class}
                ))
                continue

            # Method definition
            m_match = method_pattern.match(trimmed)
            if m_match and not trimmed.startswith("if") and not trimmed.startswith("for") and not trimmed.startswith("while"):
                return_type = m_match.group(1).strip()
                method_name = m_match.group(2).strip()
                params_str = m_match.group(3).strip()
                params = [p.strip().split()[-1] for p in params_str.split(',') if p.strip()]

                if method_name not in ("if", "for", "while", "switch", "catch"):
                    end_line = self._estimate_end_line(lines, idx - 1)
                    snippet = "\n".join(lines[idx - 1 : end_line])

                    elements.append(CodeElement(
                        name=method_name,
                        element_type=ElementType.METHOD,
                        line_start=idx,
                        line_end=end_line,
                        parameters=params,
                        returns=return_type,
                        parent=current_class,
                        code_snippet=snippet
                    ))

        return ParseResult(
            file_path=file_path,
            language="java",
            elements=elements,
            imports=imports,
            syntax_valid=True
        )

    def _estimate_end_line(self, lines: List[str], start_idx: int) -> int:
        open_braces = 0
        found_brace = False
        for i in range(start_idx, len(lines)):
            line = lines[i]
            for char in line:
                if char == '{':
                    open_braces += 1
                    found_brace = True
                elif char == '}':
                    open_braces -= 1
            if found_brace and open_braces <= 0:
                return i + 1
        return min(len(lines), start_idx + 20)
