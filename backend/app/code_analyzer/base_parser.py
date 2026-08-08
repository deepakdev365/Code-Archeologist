from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel

class ElementType(str, Enum):
    FUNCTION = "function"
    METHOD = "method"
    CLASS = "class"
    IMPORT = "import"
    UNKNOWN = "unknown"

class CodeElement(BaseModel):
    name: str
    element_type: ElementType
    line_start: int
    line_end: int
    docstring: Optional[str] = None
    parameters: List[str] = []
    returns: Optional[str] = None
    parent: Optional[str] = None
    code_snippet: Optional[str] = None
    metadata: Dict[str, Any] = {}

class ImportElement(BaseModel):
    module: str
    imported_names: List[str] = []
    alias: Optional[str] = None

class ParseResult(BaseModel):
    file_path: str
    language: str
    elements: List[CodeElement] = []
    imports: List[ImportElement] = []
    syntax_valid: bool = True
    error_message: Optional[str] = None

class BaseCodeParser:
    """Abstract Base Class for language specific code parsers."""
    
    def parse(self, code_content: str, file_path: str) -> ParseResult:
        raise NotImplementedError("Subclasses must implement parse()")
