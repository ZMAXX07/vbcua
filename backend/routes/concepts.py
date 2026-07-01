from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.dependencies.db import get_db
from backend.dependencies.auth import get_current_user
from backend.schemas import ReferenceConceptCreate, ReferenceConceptUpdate, ReferenceConceptResponse
from backend.models import User
from backend.crud import concept as concept_crud

router = APIRouter(prefix="/concepts", tags=["Reference Concepts"])

@router.post("/", response_model=ReferenceConceptResponse, status_code=201)
def create_concept(
    concept_in: ReferenceConceptCreate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """Create a new reference concept (requires authentication)."""
    return concept_crud.create_concept(db, concept_in)

@router.get("/", response_model=list[ReferenceConceptResponse])
def list_concepts(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """List all reference concepts (requires authentication)."""
    return concept_crud.get_concepts(db, skip=skip, limit=limit)

@router.get("/{concept_id}", response_model=ReferenceConceptResponse)
def get_concept(
    concept_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """Get a reference concept by ID (requires authentication)."""
    return concept_crud.get_concept(db, concept_id)

@router.put("/{concept_id}", response_model=ReferenceConceptResponse)
def update_concept(
    concept_id: int,
    concept_in: ReferenceConceptUpdate,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """Update a reference concept by ID (requires authentication)."""
    db_concept = concept_crud.get_concept(db, concept_id)
    return concept_crud.update_concept(db, db_concept, concept_in)

@router.delete("/{concept_id}", response_model=ReferenceConceptResponse)
def delete_concept(
    concept_id: int,
    db: Session = Depends(get_db),
    current: User = Depends(get_current_user)
):
    """Delete a reference concept by ID (requires authentication)."""
    return concept_crud.delete_concept(db, concept_id)
