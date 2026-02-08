import pytest
from app.core.encryption import encrypt_value, decrypt_value, encrypt_dict, decrypt_dict


def test_encrypt_decrypt_value():
    plaintext = "my-secret-token-12345"
    encrypted = encrypt_value(plaintext)
    assert encrypted != plaintext
    decrypted = decrypt_value(encrypted)
    assert decrypted == plaintext


def test_encrypt_decrypt_empty_string():
    plaintext = ""
    encrypted = encrypt_value(plaintext)
    decrypted = decrypt_value(encrypted)
    assert decrypted == plaintext


def test_encrypt_dict_shallow():
    data = {
        "access_token": "ghp_abc123",
        "organization": "my-org",
        "count": 42,
    }
    encrypted = encrypt_dict(data)
    assert encrypted["access_token"] != "ghp_abc123"
    assert encrypted["organization"] != "my-org"
    assert encrypted["count"] == 42

    decrypted = decrypt_dict(encrypted)
    assert decrypted["access_token"] == "ghp_abc123"
    assert decrypted["organization"] == "my-org"
    assert decrypted["count"] == 42


def test_decrypt_dict_handles_non_encrypted_strings():
    data = {"key": "not-encrypted-value", "number": 10}
    result = decrypt_dict(data)
    assert result["key"] == "not-encrypted-value"
    assert result["number"] == 10
