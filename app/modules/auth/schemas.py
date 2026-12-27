from datetime import datetime

from pydantic import BaseModel, EmailStr, Field,ConfigDict
from app.modules.auth.enums import UserRole

class RegisterRequest(BaseModel):
    email : EmailStr
    password : str = Field(min_length=8,max_length=128)
    nom : str = Field(min_length=2,max_length=120)
    prenom: str = Field(min_length=2, max_length=120)
    telephone : str = Field(min_length=6,max_length=30)
    adresse : str |None = Field(default=None,max_length=255)


class LoginRequest(BaseModel):
    email : EmailStr
    password : str

class TokenResponse(BaseModel):
    access_token : str
    access_token : str = "bearer"

class UserMeResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id : int
    email : str
    role  : UserRole
    actif : bool
    created_at : datetime
    client_expediteur_id: int | None = None
    livreur_id: int | None = None

    model_config = {"from_attributes":True}