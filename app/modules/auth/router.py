from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_user
from app.modules.auth.model import Utilisateur
from app.modules.auth.schemas import LoginRequest, RegisterRequest, TokenResponse, UserMeResponse
from app.modules.auth.service import AuthService

router = APIRouter(prefix="/auth",tags=["auth"])

@router.post("/register",response_model=UserMeResponse,status_code=status.HTTP_201_CREATED)
def register(payload:RegisterRequest,db:Session=Depends(get_db))->UserMeResponse:
    service = AuthService(db)
    # user = service.register(payload)
    user = service.register_client(payload)
    return UserMeResponse.model_validate(user)

@router.post("/login",response_model=TokenResponse)
def login(payload:LoginRequest,db:Session=Depends(get_db))->TokenResponse:
    service = AuthService(db)
    return service.login(payload)

@router.get("/me",response_model=UserMeResponse)
def me(current_user:Utilisateur=Depends(get_current_user))->UserMeResponse:
    return UserMeResponse.model_validate(current_user)