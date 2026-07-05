from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from fastapi import HTTPException, status

from app.models.users_model import User
from app.schemas.auth_schema import SignUpRequest, LoginRequest, UserResponse
from app.utils.password_utils import hash_password, verify_password
from app.utils.jwt_utils import create_access_token


class AuthService:
    @staticmethod
    def _auth_response(message: str, user: User) -> dict:
        return {
            "message": message,
            "access_token": create_access_token(data={"sub": str(user.id)}),
            "token_type": "bearer",
            "user": UserResponse.model_validate(user),
        }

    @staticmethod
    def signup(request: SignUpRequest, db: Session):
        existing_user = db.query(User).filter(User.email == request.email).first()

        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email is already registered",
            )

        new_user = User(
            first_name=request.first_name,
            last_name=request.last_name,
            email=request.email,
            password_hash=hash_password(request.password),
        )

        try:
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
        except SQLAlchemyError:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to create user",
            )

        return AuthService._auth_response("User created successfully", new_user)

    @staticmethod
    def login(request: LoginRequest, db: Session):
        user = db.query(User).filter(User.email == request.email).first()

        if not user or not verify_password(request.password, user.password_hash):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        if not user.is_active:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User account is inactive",
            )

        return AuthService._auth_response("Login successful", user)

    @staticmethod
    def get_me(current_user: User) -> UserResponse:
        return UserResponse.model_validate(current_user)
