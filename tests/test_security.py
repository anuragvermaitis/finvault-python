from datetime import timedelta

import pytest

from app.core.security import TokenType, create_token, decode_token, hash_password, verify_password


def test_password_hash_verification_roundtrip():
    hashed = hash_password("a-very-strong-password")

    assert hashed != "a-very-strong-password"
    assert verify_password("a-very-strong-password", hashed)
    assert not verify_password("wrong-password", hashed)


def test_jwt_rejects_wrong_token_type():
    token = create_token(
        subject="user-id",
        token_type=TokenType.ACCESS,
        expires_delta=timedelta(minutes=5),
    )

    with pytest.raises(ValueError, match="Invalid token type"):
        decode_token(token, TokenType.REFRESH)
