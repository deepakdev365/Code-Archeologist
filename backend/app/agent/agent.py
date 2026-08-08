from typing import Optional
from app.skills.code_history import CodeHistorySkill, CodeHistoryResult
from app.agent.llm_provider import get_llm_provider, BaseLLMProvider
from app.agent.models import ArchaeologyReport

class CodeArchaeologistAgent:
    """
    CodeArchaeologistAgent reconstructs the likely purpose and historical context of code elements
    strictly using repository evidence collected by CodeHistorySkill.
    """

    def __init__(self, provider: Optional[BaseLLMProvider] = None):
        self.provider = provider or get_llm_provider()

    def investigate(
        self,
        repo_path: str,
        file_path: str,
        element_name: Optional[str] = None,
        line_number: Optional[int] = None
    ) -> ArchaeologyReport:
        """
        Investigate a code element:
        1. Run CodeHistorySkill to extract deterministic evidence (Git commits, blame, AST definitions, call usages, tests).
        2. Delegate evidence interpretation to LLM provider (or Mock fallback).
        3. Return grounded ArchaeologyReport.
        """
        # Collect evidence using custom CodeHistorySkill
        evidence: CodeHistoryResult = CodeHistorySkill.run(
            repo_path=repo_path,
            file_path=file_path,
            element_name=element_name,
            line_number=line_number
        )

        # Generate report via Provider
        report: ArchaeologyReport = self.provider.generate_report(evidence)
        return report
