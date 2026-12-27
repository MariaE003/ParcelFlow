from collections.abc import Callable

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import ForbiddenException, UnauthorizedException
from app.modules.auth.enums import UserRole
from app.modules.auth.model import Utilisateur
from app.modules.auth.security import decode_access_token

bearer_schema = HTTPBearer(auto_error=False)

def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_schema),
    db: Session = Depends(get_db)
) -> Utilisateur:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedException("Authentification requise")
    payload = decode_access_token(credentials.credentials)
    sub = payload.get("sub")
    if not sub:
        raise UnauthorizedException("Payload JWT invalide")

    try:
        user_id = int(sub)
    except ValueError as exc:
        raise UnauthorizedException("Identifiant utilisateur invalide") from exc

    user = db.query(Utilisateur).filter(Utilisateur.id == user_id).first()

    if user is None or not user.actif:
        raise UnauthorizedException("Utilisateur introuvable ou inactif")
    return  user

def require_roles(*allowed_roles:UserRole)->Callable[..., Utilisateur]:
    def _role_checker(current_user: Utilisateur = Depends(get_current_user)) -> Utilisateur:
        if current_user.role not in allowed_roles:
            raise ForbiddenException("Vous n'avez pas les droits necessaire")
        return  current_user
    return _role_checker
