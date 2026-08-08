# Developer & AI Agent Guidelines — Code Archeologist

This document contains rules and principles for AI coding agents and human developers modifying Code Archeologist.

---

## 📜 Core Agent Principles

1. **Strict Evidence Grounding**
   - Never invent repository history, commit hashes, dates, authors, blame data, function signatures, or call locations.
   - All factual data MUST originate from deterministic tools (`GitAnalyzer` and `CodeAnalyzer`).

2. **Facts vs. Inferences vs. Unknowns**
   - Always keep facts and inferences strictly separated in models and UI representation.
   - Every inference MUST cite supporting fact IDs.
   - If evidence is missing, state "Insufficient evidence" explicitly rather than guessing.

3. **No Secret Exposure**
   - Never commit API keys, GitHub tokens, or credentials.
   - Read keys from environment variables exclusively (`GEMINI_API_KEY`, `OPENAI_API_KEY`).

4. **Test-Driven Reliability**
   - Write tests for every core feature, parser, analyzer, skill, and API endpoint.
   - Keep tests runnable locally and in CI (`pytest` and `npm run build`).

5. **Path Traversal Security**
   - Always validate filesystem paths against current repository boundaries before reading files using `SecuritySanitizer`.
