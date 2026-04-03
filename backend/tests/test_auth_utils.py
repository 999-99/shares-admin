"""Unit tests for password hashing utilities."""
from app.auth_utils import hash_password, verify_password


def test_hash_password_returns_string():
    hashed = hash_password("test123")
    assert isinstance(hashed, str)
    assert hashed != "test123"


def test_hash_password_produces_unique_hashes():
    h1 = hash_password("same_password")
    h2 = hash_password("same_password")
    assert h1 != h2  # bcrypt uses random salt


def test_verify_password_correct():
    hashed = hash_password("my_secret")
    assert verify_password("my_secret", hashed) is True


def test_verify_password_incorrect():
    hashed = hash_password("my_secret")
    assert verify_password("wrong_password", hashed) is False


def test_verify_password_empty():
    hashed = hash_password("nonempty")
    assert verify_password("", hashed) is False
