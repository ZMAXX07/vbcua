from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from backend.dependencies.db import get_db
from backend.dependencies.auth import get_current_user
from backend.schemas import UserCreate, UserResponse, Token
from backend.models import User
from backend.crud.user import create_user, get_user_by_username
from backend.core.security import create_access_token, verify_password
from backend.core.exceptions import InvalidCredentialsError

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=201)
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new user in the system."""
    return create_user(db, user_in)

@router.post("/login", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """Log in a user using username and password to retrieve an access token."""
    user = get_user_by_username(db, form_data.username)
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise InvalidCredentialsError("Incorrect username or password")
    
    access_token = create_access_token(data={"sub": str(user.id)})
    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/current-user", response_model=UserResponse)
def current_user(user: User = Depends(get_current_user)):
    """Get the currently logged-in user profile."""
    return user
