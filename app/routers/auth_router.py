from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.dependencies.auth_dependency import get_current_user
from app.models.users_model import User
from app.schemas.auth_schema import (
    AuthTokenResponse,
    LoginRequest,
    SignUpRequest,
    UserResponse,
)
from app.services.auth_service import AuthService


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post("/signup", response_model=AuthTokenResponse, status_code=201)
def signup(request: SignUpRequest, db: Session = Depends(get_db)):
    return AuthService.signup(request, db)


@router.post("/login", response_model=AuthTokenResponse)
def login(request: LoginRequest, db: Session = Depends(get_db)):
    return AuthService.login(request, db)


@router.post("/token", response_model=AuthTokenResponse)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    request = LoginRequest(email=form_data.username, password=form_data.password)
    return AuthService.login(request, db)


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return AuthService.get_me(current_user)
