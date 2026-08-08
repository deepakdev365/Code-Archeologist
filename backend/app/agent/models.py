from enum import Enum
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class ConfidenceLevel(str, Enum):
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"
    INSUFFICIENT = "Insufficient Evidence"

class Fact(BaseModel):
    id: str
    category: str  # "Git History", "Git Blame", "AST Structure", "Usages", "Unit Test", "Docstring"
    description: str
    source: str    # "git_commit", "git_blame", "ast_definition", "ast_usage", "unit_test", "docstring"
    metadata: Dict[str, Any] = {}

class Inference(BaseModel):
    id: str
    claim: str
    supporting_fact_ids: List[str] = []
    reasoning: str

class UnknownInfo(BaseModel):
    topic: str
    explanation: str

class TimelineItem(BaseModel):
    date: str
    commit_hash: str
    short_hash: str
    author: str
    event_description: str
    impact: str

class ArchaeologyReport(BaseModel):
    target_file: str
    target_element: str
    element_type: str
    summary: str
    purpose: str
    confidence: ConfidenceLevel
    facts: List[Fact] = []
    inferences: List[Inference] = []
    unknowns: List[UnknownInfo] = []
    timeline: List[TimelineItem] = []
    related_files: List[str] = []
    related_commits: List[str] = []
    insufficient_evidence_reason: Optional[str] = None
