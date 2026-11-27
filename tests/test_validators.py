import sys
from pathlib import Path

# Add the project root to Python's import path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest
from app.utils.validators import validate_public_url, URLValidationError


def test_rejects_localhost():
    with pytest.raises(URLValidationError):
        validate_public_url("http://localhost")


def test_rejects_private_ip():
    with pytest.raises(URLValidationError):
        validate_public_url("http://192.168.1.10")


def test_rejects_ftp_url():
    with pytest.raises(URLValidationError):
        validate_public_url("ftp://example.com")


def test_rejects_url_with_credentials():
    with pytest.raises(URLValidationError):
        validate_public_url("https://user:pass@example.com")


def test_rejects_local_domain():
    with pytest.raises(URLValidationError):
        validate_public_url("http://myserver.local")