from sqlalchemy.orm import Session

from app.core.exceptions import BadRequestException, UnauthorizedException
from app.modules.auth.enums import UserRole
from app.modules.auth.model import Utilisateur
from app.modules.auth.schemas import LoginRequest, RegisterRequest, TokenResponse
from app.modules.auth.security import create_access_token, hash_password, verify_password
from app.modules.client_expediteur.model import ClientExpediteur



class AuthService:
    def __init__(self,db:Session)->None:
        self.db = db
    def register_client(self,data:RegisterRequest)->Utilisateur:
        existing = self.db.query(Utilisateur).filter(Utilisateur.email == data.email.lower()).first()
        if existing:
            raise BadRequestException("Cet email  est deja utilise")

        client_profil = ClientExpediteur(
            nom=data.nom,
            prenom=data.prenom,
            email=data.email.lower(),
            telephone=data.telephone,
            adresse=data.adresse,
        )
        self.db.add(client_profil)
        self.db.flush()

        user = Utilisateur(
            email = data.email.lower(),
            password_hash = hash_password(data.password),
            role = UserRole.CLIENT_EXPEDITEUR,
            actif = True,
            client_expediteur_id = client_profil.id,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def login(self,data:LoginRequest)->TokenResponse:
        user = self.db.query(Utilisateur).filter(Utilisateur.email == data.email.lower()).first()
        if user is None or not verify_password(data.password,user.password_hash):
            raise UnauthorizedException("Email ou mot de passe incorrect")
        if not user.actif:
            raise UnauthorizedException("Compte desactive")
        token = create_access_token(user_id=user.id,role=user.role)
        return TokenResponse(access_token=token)

