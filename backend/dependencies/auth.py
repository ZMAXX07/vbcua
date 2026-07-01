from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from backend.dependencies.db import get_db
from backend.core.security import decode_access_token
from backend.crud.user import get_user
from backend.models import User
from backend.core.exceptions import InvalidCredentialsError

# Token URL points to login endpoint
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/auth/login")

def get_current_user(
    db: Session = Depends(get_db),
    token: str = Depends(oauth2_scheme)
) -> User:
    """FastAPI authentication dependency to obtain current user from JWT token."""
    payload = decode_access_token(token)
    user_id_str = payload.get("sub")
    if not user_id_str:
        raise InvalidCredentialsError("Could not validate credentials: sub claim missing")
    
    try:
        user_id = int(user_id_str)
        user = get_user(db, user_id)
        if not user.is_active:
            raise InvalidCredentialsError("User is inactive")
        return user
    except (ValueError, Exception):
        raise InvalidCredentialsError("Could not validate credentials")
