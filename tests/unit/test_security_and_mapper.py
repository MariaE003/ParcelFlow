from datetime import datetime, timezone
from types import SimpleNamespace
import jwt
import pytest

from app.core.config import settings
from app.core.exceptions import UnauthorizedException
from app.modules.auth.enums import UserRole
from app.modules.auth.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.modules.historique_livraison.mapper import to_response


def test_password_hash_and_verify_argon2():
    hashed = hash_password("SecretPass123")
    assert hashed != "SecretPass123"
    assert verify_password("SecretPass123", hashed) is True
    assert verify_password("WrongPass", hashed) is False


def test_jwt_encode_and_decode_valid():
    token = create_access_token(7, UserRole.GESTIONNAIRE)
    payload = decode_access_token(token)
    assert payload["sub"] == "7"
    assert payload["role"] == UserRole.GESTIONNAIRE.value


def test_jwt_tampered_raises_unauthorized():
    token = create_access_token(7, UserRole.GESTIONNAIRE)
    tampered = token[:-4] + "abcd"
    with pytest.raises(UnauthorizedException):
        decode_access_token(tampered)


def test_jwt_expired_raises_unauthorized():
    expired_payload = {
        "sub": "7",
        "role": UserRole.GESTIONNAIRE.value,
        "exp": 1,
    }
    token = jwt.encode(
        expired_payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    with pytest.raises(UnauthorizedException):
        decode_access_token(token)


def test_historique_mapper_to_response():
    obj = SimpleNamespace(
        id=1,
        statut="créé",
        commentaire="Initial",
        date_changement=datetime.now(timezone.utc),
        id_colis=10,
    )
    resp = to_response(obj)
    assert resp.id == 1
    assert resp.id_colis == 10