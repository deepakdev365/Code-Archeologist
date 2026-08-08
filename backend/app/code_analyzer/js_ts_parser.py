import os
import json
import tempfile
import subprocess
from typing import List, Optional
from app.code_analyzer.base_parser import BaseCodeParser, ParseResult, CodeElement, ElementType, ImportElement

class JSTSParser(BaseCodeParser):
    """JavaScript / TypeScript AST Parser powered by Node engine."""

    def __init__(self):
        self.script_path = os.path.join(os.path.dirname(__file__), "node_js_parser.js")

    def parse(self, code_content: str, file_path: str) -> ParseResult:
        # Create temporary file if content is passed directly
        lines = code_content.splitlines()

        temp_file = None
        target_path = file_path

        if not os.path.exists(file_path):
            temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.ts', delete=False, encoding='utf-8')
            temp_file.write(code_content)
            temp_file.close()
            target_path = temp_file.name

        try:
            cmd = ["node", self.script_path, target_path]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=10)

            if proc.returncode == 0 and proc.stdout.strip():
                data = json.loads(proc.stdout)
                
                elements = []
                for item in data.get("elements", []):
                    line_start = item.get("line_start", 1)
                    line_end = item.get("line_end", line_start)
                    snippet = "\n".join(lines[line_start - 1 : line_end]) if line_start <= len(lines) else ""

                    elements.append(CodeElement(
                        name=item.get("name", "anonymous"),
                        element_type=ElementType(item.get("element_type", "function")),
                        line_start=line_start,
                        line_end=line_end,
                        docstring=item.get("docstring"),
                        parameters=item.get("parameters", []),
                        returns=item.get("returns"),
                        parent=item.get("parent"),
                        code_snippet=snippet,
                        metadata=item.get("metadata", {})
                    ))

                imports = []
                for imp in data.get("imports", []):
                    imports.append(ImportElement(
                        module=imp.get("module", ""),
                        imported_names=imp.get("imported_names", []),
                        alias=imp.get("alias")
                    ))

                return ParseResult(
                    file_path=file_path,
                    language="javascript" if file_path.endswith((".js", ".jsx")) else "typescript",
                    elements=elements,
                    imports=imports,
                    syntax_valid=data.get("syntax_valid", True),
                    error_message=data.get("error_message")
                )
            else:
                return ParseResult(
                    file_path=file_path,
                    language="javascript",
                    syntax_valid=False,
                    error_message=proc.stderr or "Node parser error"
                )
        except Exception as e:
            return ParseResult(
                file_path=file_path,
                language="javascript",
                syntax_valid=False,
                error_message=f"Parser execution failed: {str(e)}"
            )
        finally:
            if temp_file and os.path.exists(temp_file.name):
                try:
                    os.remove(temp_file.name)
                except Exception:
                    pass
