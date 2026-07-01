from sqlalchemy.orm import Session
from backend.models import User
from backend.schemas import UserCreate, UserUpdate
from backend.core.security import hash_password
from backend.core.exceptions import EntityNotFoundError, EntityAlreadyExistsError

def get_user(db: Session, user_id: int) -> User:
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise EntityNotFoundError(f"User with ID {user_id} not found")
    return db_user

def get_user_by_username(db: Session, username: str) -> User | None:
    return db.query(User).filter(User.username == username).first()

def get_user_by_email(db: Session, email: str) -> User | None:
    return db.query(User).filter(User.email == email).first()

def get_users(db: Session, skip: int = 0, limit: int = 100) -> list[User]:
    return db.query(User).offset(skip).limit(limit).all()

def create_user(db: Session, user: UserCreate) -> User:
    # Check if username or email already exists
    if get_user_by_username(db, user.username):
        raise EntityAlreadyExistsError("Username is already registered")
    if get_user_by_email(db, user.email):
        raise EntityAlreadyExistsError("Email is already registered")
        
    hashed_pwd = hash_password(user.password)
    db_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_pwd,
        is_active=True
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, db_user: User, user_update: UserUpdate) -> User:
    if user_update.email is not None and user_update.email != db_user.email:
        # Check email uniqueness
        if get_user_by_email(db, user_update.email):
            raise EntityAlreadyExistsError("Email is already in use")
        db_user.email = user_update.email
        
    if user_update.password is not None:
        db_user.hashed_password = hash_password(user_update.password)
        
    if user_update.is_active is not None:
        db_user.is_active = user_update.is_active

    db.commit()
    db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int) -> User:
    db_user = get_user(db, user_id)
    db.delete(db_user)
    db.commit()
    return db_user
