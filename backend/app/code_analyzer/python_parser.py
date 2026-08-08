import ast
from typing import List, Optional
from app.code_analyzer.base_parser import BaseCodeParser, ParseResult, CodeElement, ElementType, ImportElement

class PythonASTVisitor(ast.NodeVisitor):
    def __init__(self, code_lines: List[str]):
        self.code_lines = code_lines
        self.elements: List[CodeElement] = []
        self.imports: List[ImportElement] = []
        self.current_class: Optional[str] = None

    def visit_Import(self, node: ast.Import):
        for alias in node.names:
            self.imports.append(ImportElement(
                module=alias.name,
                alias=alias.asname
            ))
        self.generic_visit(node)

    def visit_ImportFrom(self, node: ast.ImportFrom):
        module_name = node.module or ""
        imported_names = [alias.name for alias in node.names]
        self.imports.append(ImportElement(
            module=module_name,
            imported_names=imported_names
        ))
        self.generic_visit(node)

    def visit_ClassDef(self, node: ast.ClassDef):
        line_start = node.lineno
        line_end = getattr(node, 'end_lineno', line_start)
        docstring = ast.get_docstring(node)
        bases = [b.id for b in node.bases if isinstance(b, ast.Name)]

        snippet = "\n".join(self.code_lines[line_start - 1 : line_end])
        self.elements.append(CodeElement(
            name=node.name,
            element_type=ElementType.CLASS,
            line_start=line_start,
            line_end=line_end,
            docstring=docstring,
            parameters=bases,
            code_snippet=snippet,
            metadata={"bases": bases}
        ))

        old_class = self.current_class
        self.current_class = node.name
        self.generic_visit(node)
        self.current_class = old_class

    def visit_FunctionDef(self, node: ast.FunctionDef):
        self._handle_function(node)

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef):
        self._handle_function(node, is_async=True)

    def _handle_function(self, node, is_async: bool = False):
        line_start = node.lineno
        line_end = getattr(node, 'end_lineno', line_start)
        docstring = ast.get_docstring(node)
        params = [arg.arg for arg in node.args.args]

        returns_str = None
        if node.returns:
            if isinstance(node.returns, ast.Name):
                returns_str = node.returns.id
            elif isinstance(node.returns, ast.Constant):
                returns_str = str(node.returns.value)

        elem_type = ElementType.METHOD if self.current_class else ElementType.FUNCTION
        snippet = "\n".join(self.code_lines[line_start - 1 : line_end])

        self.elements.append(CodeElement(
            name=node.name,
            element_type=elem_type,
            line_start=line_start,
            line_end=line_end,
            docstring=docstring,
            parameters=params,
            returns=returns_str,
            parent=self.current_class,
            code_snippet=snippet,
            metadata={"is_async": is_async}
        ))
        
        # Don't recurse into nested functions for element discovery unless desired
        # Keep current class context intact
        old_class = self.current_class
        self.generic_visit(node)
        self.current_class = old_class


class PythonParser(BaseCodeParser):
    """Python source code parser using native `ast` module."""

    def parse(self, code_content: str, file_path: str) -> ParseResult:
        try:
            tree = ast.parse(code_content, filename=file_path)
            lines = code_content.splitlines()
            visitor = PythonASTVisitor(lines)
            visitor.visit(tree)

            return ParseResult(
                file_path=file_path,
                language="python",
                elements=visitor.elements,
                imports=visitor.imports,
                syntax_valid=True
            )
        except SyntaxError as se:
            return ParseResult(
                file_path=file_path,
                language="python",
                syntax_valid=False,
                error_message=f"SyntaxError at line {se.lineno}: {se.msg}"
            )
        except Exception as e:
            return ParseResult(
                file_path=file_path,
                language="python",
                syntax_valid=False,
                error_message=f"Parsing error: {str(e)}"
            )
