import os
import re

class SecuritySanitizer:
    """Security utility for path traversal protection and secret scrubbing."""

    SECRET_PATTERNS = [
        re.compile(r'(?i)(api[_-]?key|secret|token|password|auth_token)\s*[:=]\s*["\']?([a-zA-Z0-9_\-]{16,})["\']?'),
        re.compile(r'ghp_[a-zA-Z0-9]{36}'),
        re.compile(r'sk-[a-zA-Z0-9]{48}')
    ]

    @staticmethod
    def validate_path_containment(base_dir: str, target_path: str) -> str:
        """Ensure target_path does not traverse outside base_dir boundary."""
        abs_base = os.path.abspath(base_dir)
        abs_target = os.path.abspath(target_path)
        if not abs_target.startswith(abs_base):
            raise PermissionError(f"Security Alert: Path traversal attempt blocked for path '{target_path}'")
        return abs_target

    @classmethod
    def redact_secrets(cls, text: str) -> str:
        """Redact sensitive API keys or tokens from text strings."""
        if not text:
            return ""
        sanitized = text
        sanitized = re.sub(r'ghp_[a-zA-Z0-9]{36}', '[REDACTED_GITHUB_TOKEN]', sanitized)
        sanitized = re.sub(r'sk-[a-zA-Z0-9]{32,}', '[REDACTED_OPENAI_KEY]', sanitized)
        sanitized = re.sub(r'AIzaSy[a-zA-Z0-9_\-]{33}', '[REDACTED_GEMINI_KEY]', sanitized)
        return sanitized
