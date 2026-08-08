import json
import requests
from typing import Optional, List
from app.config import settings
from app.skills.code_history import CodeHistoryResult
from app.agent.models import (
    ArchaeologyReport, Fact, Inference, UnknownInfo, TimelineItem, ConfidenceLevel
)

class BaseLLMProvider:
    """Abstract Base Class for LLM archaeology evidence interpreters."""
    
    def generate_report(self, evidence: CodeHistoryResult) -> ArchaeologyReport:
        raise NotImplementedError("Subclasses must implement generate_report()")

class MockFallbackProvider(BaseLLMProvider):
    """
    Deterministic Mock / Heuristic Provider.
    Generates grounded archaeology reports without calling external AI APIs.
    Used when no API keys are provided.
    """

    def generate_report(self, evidence: CodeHistoryResult) -> ArchaeologyReport:
        target = evidence.target
        history = evidence.history
        blame = evidence.blame
        usages = evidence.usage
        tests = evidence.tests
        docstrings = target.docstring

        facts: List[Fact] = []
        inferences: List[Inference] = []
        unknowns: List[UnknownInfo] = []
        timeline: List[TimelineItem] = []
        fact_counter = 1

        # Check for insufficient evidence
        if not history and not blame and not target.code_snippet:
            return ArchaeologyReport(
                target_file=target.file_path,
                target_element=target.element_name,
                element_type=target.element_type,
                summary="Insufficient repository evidence available.",
                purpose="Cannot be determined due to missing Git history and source context.",
                confidence=ConfidenceLevel.INSUFFICIENT,
                insufficient_evidence_reason="The repository does not contain commit history or source code for this element.",
                unknowns=[
                    UnknownInfo(
                        topic="Historical Purpose",
                        explanation="No commit logs, blame annotations, or source definitions were found for this file."
                    )
                ]
            )

        # 1. Fact Extraction: Git Commits
        commit_fact_ids = []
        if history:
            for idx, c in enumerate(reversed(history[:5]), start=1):
                f_id = f"F{fact_counter}"
                fact_counter += 1
                commit_fact_ids.append(f_id)

                summary_msg = c.get("summary") or c.get("message", "")
                facts.append(Fact(
                    id=f_id,
                    category="Git History",
                    description=f"Commit {c['short_hash']} by {c['author']} on {c['date'][:10]}: '{summary_msg}'",
                    source="git_commit",
                    metadata={"hash": c["hash"], "author": c["author"], "date": c["date"]}
                ))

                # Add to timeline
                timeline.append(TimelineItem(
                    date=c["date"][:10],
                    commit_hash=c["hash"],
                    short_hash=c["short_hash"],
                    author=c["author"],
                    event_description=summary_msg,
                    impact=f"Modified lines in {target.file_path}"
                ))

        # 2. Fact Extraction: Git Blame
        if blame:
            authors = sorted(list(set(b["author"] for b in blame)))
            f_id = f"F{fact_counter}"
            fact_counter += 1
            facts.append(Fact(
                id=f_id,
                category="Git Blame",
                description=f"Lines {target.line_start}-{target.line_end} were last modified by author(s): {', '.join(authors)}",
                source="git_blame",
                metadata={"authors": authors, "line_range": [target.line_start, target.line_end]}
            ))

        # 3. Fact Extraction: AST Usages
        usage_fact_ids = []
        if usages:
            f_id = f"F{fact_counter}"
            fact_counter += 1
            usage_fact_ids.append(f_id)

            sample_locs = [f"{u['file_path']}:L{u['line_number']}" for u in usages[:3]]
            facts.append(Fact(
                id=f_id,
                category="Usages",
                description=f"Referenced in {len(usages)} location(s) across the repository (e.g. {', '.join(sample_locs)})",
                source="ast_usage",
                metadata={"usage_count": len(usages)}
            ))

        # 4. Fact Extraction: Unit Tests
        test_fact_ids = []
        if tests:
            f_id = f"F{fact_counter}"
            fact_counter += 1
            test_fact_ids.append(f_id)

            test_files = [t["file_path"] for t in tests]
            facts.append(Fact(
                id=f_id,
                category="Unit Test",
                description=f"Covered by test suite(s): {', '.join(test_files)}",
                source="unit_test",
                metadata={"test_files": test_files}
            ))

        # 5. Fact Extraction: Docstring
        if docstrings:
            f_id = f"F{fact_counter}"
            fact_counter += 1
            facts.append(Fact(
                id=f_id,
                category="Docstring",
                description=f"Code documentation states: '{docstrings.strip()}'",
                source="docstring"
            ))

        # Synthesis & Inferences
        summary_text = docstrings.strip() if docstrings else f"{target.element_type.capitalize()} '{target.element_name}' in {target.file_path}."
        
        purpose_text = ""
        if history:
            latest_msg = history[0].get("summary") or history[0].get("message", "")
            purpose_text = f"Introduced/updated to implement '{latest_msg}'."
        else:
            purpose_text = f"Provides {target.element_type} functionality within {target.file_path}."

        if commit_fact_ids:
            inferences.append(Inference(
                id="I1",
                claim=f"The code was introduced or modified for the functionality described in commit '{history[0].get('summary', '')}'",
                supporting_fact_ids=commit_fact_ids[:2],
                reasoning="Extracted from commit log messages touching this line range."
            ))

        if usage_fact_ids:
            inferences.append(Inference(
                id="I2",
                claim=f"'{target.element_name}' serves as an active dependency used by other components in the repository.",
                supporting_fact_ids=usage_fact_ids,
                reasoning=f"Found {len(usages)} active call invocation(s) in codebase files."
            ))

        if test_fact_ids:
            inferences.append(Inference(
                id="I3",
                claim=f"Verification requirements for '{target.element_name}' are enforced by dedicated automated unit tests.",
                supporting_fact_ids=test_fact_ids,
                reasoning="Identified references in test suite files."
            ))

        # Unknowns
        unknowns.append(UnknownInfo(
            topic="Original Business Requirement",
            explanation="The external issue tracker ticket or business user story that originally initiated this change is not documented in the repository."
        ))

        # Confidence Calculation
        if len(facts) >= 3 and history:
            confidence = ConfidenceLevel.HIGH
        elif history or usages:
            confidence = ConfidenceLevel.MEDIUM
        else:
            confidence = ConfidenceLevel.LOW

        related_files_list = [u["file_path"] for u in usages[:5]] + [t["file_path"] for t in tests]
        related_commits_list = [c["hash"] for c in history[:5]]

        return ArchaeologyReport(
            target_file=target.file_path,
            target_element=target.element_name,
            element_type=target.element_type,
            summary=summary_text,
            purpose=purpose_text,
            confidence=confidence,
            facts=facts,
            inferences=inferences,
            unknowns=unknowns,
            timeline=timeline,
            related_files=list(set(related_files_list)),
            related_commits=related_commits_list
        )


class RealLLMProvider(BaseLLMProvider):
    """
    Real LLM Provider for Gemini or OpenAI API key integration.
    Synthesizes archaeology report grounded strictly in supplied JSON evidence.
    """

    def __init__(self, provider_type: str = "gemini", api_key: str = ""):
        self.provider_type = provider_type
        self.api_key = api_key

    def generate_report(self, evidence: CodeHistoryResult) -> ArchaeologyReport:
        # Fallback to Mock if API key missing
        if not self.api_key:
            return MockFallbackProvider().generate_report(evidence)

        # Call Gemini or OpenAI via REST API
        try:
            if self.provider_type == "gemini":
                return self._call_gemini(evidence)
            elif self.provider_type == "openai":
                return self._call_openai(evidence)
            else:
                return MockFallbackProvider().generate_report(evidence)
        except Exception:
            # Safe fallback if external AI API fails or timeouts
            return MockFallbackProvider().generate_report(evidence)

    def _call_gemini(self, evidence: CodeHistoryResult) -> ArchaeologyReport:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.api_key}"
        prompt = self._build_prompt(evidence)

        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"}
        }

        res = requests.post(url, json=payload, timeout=15)
        if res.status_code == 200:
            content = res.json()["candidates"][0]["content"]["parts"][0]["text"]
            return ArchaeologyReport.model_validate_json(content)
        return MockFallbackProvider().generate_report(evidence)

    def _call_openai(self, evidence: CodeHistoryResult) -> ArchaeologyReport:
        url = "https://api.openai.com/v1/chat/completions"
        prompt = self._build_prompt(evidence)

        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": "gpt-4o-mini",
            "messages": [{"role": "system", "content": prompt}],
            "response_format": {"type": "json_object"}
        }

        res = requests.post(url, headers=headers, json=payload, timeout=15)
        if res.status_code == 200:
            content = res.json()["choices"][0]["message"]["content"]
            return ArchaeologyReport.model_validate_json(content)
        return MockFallbackProvider().generate_report(evidence)

    def _build_prompt(self, evidence: CodeHistoryResult) -> str:
        evidence_json = evidence.model_dump_json(indent=2)
        return f"""You are CodeArchaeologistAgent. Analyze the following repository evidence and explain why the targeted code exists.

STRICT GROUNDING RULES:
1. Every FACT must be directly supported by the provided JSON evidence (commit hashes, authors, blame lines, AST definitions, call usages, test files).
2. NEVER invent a historical reason, commit hash, date, or author that is not in the evidence.
3. If evidence is lacking, explicitly state 'Insufficient evidence' and set confidence to 'Insufficient Evidence'.
4. Clearly separate FACTS, INFERENCES, and UNKNOWNS.

EVIDENCE JSON:
{evidence_json}

Return output as a strictly formatted JSON matching this structure:
{{
  "target_file": "{evidence.target.file_path}",
  "target_element": "{evidence.target.element_name}",
  "element_type": "{evidence.target.element_type}",
  "summary": "<Concise overview>",
  "purpose": "<Why this code exists>",
  "confidence": "High" | "Medium" | "Low" | "Insufficient Evidence",
  "facts": [
    {{"id": "F1", "category": "Git History", "description": "...", "source": "git_commit", "metadata": {{}}}}
  ],
  "inferences": [
    {{"id": "I1", "claim": "...", "supporting_fact_ids": ["F1"], "reasoning": "..."}}
  ],
  "unknowns": [
    {{"topic": "...", "explanation": "..."}}
  ],
  "timeline": [
    {{"date": "YYYY-MM-DD", "commit_hash": "...", "short_hash": "...", "author": "...", "event_description": "...", "impact": "..."}}
  ],
  "related_files": [],
  "related_commits": []
}}
"""


def get_llm_provider() -> BaseLLMProvider:
    """Factory function returning active LLM provider based on settings."""
    provider_name = settings.AI_PROVIDER.lower()

    if provider_name == "gemini" and settings.GEMINI_API_KEY:
        return RealLLMProvider(provider_type="gemini", api_key=settings.GEMINI_API_KEY)
    elif provider_name == "openai" and settings.OPENAI_API_KEY:
        return RealLLMProvider(provider_type="openai", api_key=settings.OPENAI_API_KEY)
    else:
        return MockFallbackProvider()
