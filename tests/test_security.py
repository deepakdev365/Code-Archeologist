import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.security.security import SecuritySanitizer

def test_path_containment():
    base = os.path.abspath(os.path.dirname(__file__))
    valid = os.path.join(base, "test_api.py")
    assert SecuritySanitizer.validate_path_containment(base, valid) == os.path.abspath(valid)

    with pytest.raises(PermissionError):
        SecuritySanitizer.validate_path_containment(base, "../../etc/passwd")

def test_secret_redaction():
    raw = "My API key is api_key = 'sk-123456789012345678901234567890123456789012345678'"
    sanitized = SecuritySanitizer.redact_secrets(raw)
    assert "sk-12345" not in sanitized
    assert "[REDACTED_OPENAI_KEY]" in sanitized
