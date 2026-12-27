from datetime import datetime, timedelta, timezone

import jwt
from dns.dnssecalgs import algorithms
from pwdlib import PasswordHash

from app.core.config import settings
from app.core.exceptions import UnauthorizedException
from app.modules.auth.enums import UserRole

password_hasher = PasswordHash.recommended()

def hash_password(password)->str:
    return password_hasher.hash(password)

def verify_password(plain_password:str, hashed_password:str)->bool:
    return  password_hasher.verify(plain_password,hashed_password)

def create_access_token(user_id:int, role:UserRole)->str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    payload = {
        "sub" : str(user_id),
        "role":role.value,
        'exp': expire
    }
    return jwt.encode(payload,settings.jwt_secret_key,algorithm=settings.jwt_algorithm)

def decode_access_token(token: str) -> dict:
    try:
        return jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.ExpiredSignatureError as exc:
        raise UnauthorizedException("Token expire") from exc
    except jwt.InvalidTokenError as exc:
        raise UnauthorizedException("Token invalide") from exc