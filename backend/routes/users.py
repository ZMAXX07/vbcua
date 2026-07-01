from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.dependencies.db import get_db
from backend.dependencies.auth import get_current_user
from backend.schemas import UserCreate, UserUpdate, UserResponse
from backend.models import User
from backend.crud import user as user_crud

router = APIRouter(prefix="/users", tags=["Users"])

@router.post("/", response_model=UserResponse, status_code=201)
def create_user(
    user_in: UserCreate, 
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """Create a new user (requires authentication)."""
    return user_crud.create_user(db, user_in)

@router.get("/", response_model=list[UserResponse])
def list_users(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """List all users (requires authentication)."""
    return user_crud.get_users(db, skip=skip, limit=limit)

@router.get("/{user_id}", response_model=UserResponse)
def get_user_by_id(
    user_id: int, 
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """Get a user by ID (requires authentication)."""
    return user_crud.get_user(db, user_id)

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int, 
    user_in: UserUpdate, 
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """Update a user profile by ID (requires authentication)."""
    db_user = user_crud.get_user(db, user_id)
    return user_crud.update_user(db, db_user, user_in)

@router.delete("/{user_id}", response_model=UserResponse)
def delete_user(
    user_id: int, 
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """Delete a user by ID (requires authentication)."""
    return user_crud.delete_user(db, user_id)
