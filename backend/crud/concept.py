from sqlalchemy.orm import Session
from backend.models import ReferenceConcept
from backend.schemas import ReferenceConceptCreate, ReferenceConceptUpdate
from backend.core.exceptions import EntityNotFoundError, EntityAlreadyExistsError

def get_concept(db: Session, concept_id: int) -> ReferenceConcept:
    db_concept = db.query(ReferenceConcept).filter(ReferenceConcept.id == concept_id).first()
    if not db_concept:
        raise EntityNotFoundError(f"Reference Concept with ID {concept_id} not found")
    return db_concept

def get_concept_by_title(db: Session, title: str) -> ReferenceConcept | None:
    return db.query(ReferenceConcept).filter(ReferenceConcept.title == title).first()

def get_concepts(db: Session, skip: int = 0, limit: int = 100) -> list[ReferenceConcept]:
    return db.query(ReferenceConcept).offset(skip).limit(limit).all()

def create_concept(db: Session, concept: ReferenceConceptCreate) -> ReferenceConcept:
    if get_concept_by_title(db, concept.title):
        raise EntityAlreadyExistsError(f"Reference Concept '{concept.title}' already exists")
    
    db_concept = ReferenceConcept(
        title=concept.title,
        description=concept.description,
        keywords=concept.keywords
    )
    db.add(db_concept)
    db.commit()
    db.refresh(db_concept)
    return db_concept

def update_concept(db: Session, db_concept: ReferenceConcept, concept_update: ReferenceConceptUpdate) -> ReferenceConcept:
    if concept_update.title is not None and concept_update.title != db_concept.title:
        if get_concept_by_title(db, concept_update.title):
            raise EntityAlreadyExistsError(f"Reference Concept with title '{concept_update.title}' already exists")
        db_concept.title = concept_update.title
        
    if concept_update.description is not None:
        db_concept.description = concept_update.description
        
    if concept_update.keywords is not None:
        db_concept.keywords = concept_update.keywords

    db.commit()
    db.refresh(db_concept)
    return db_concept

def delete_concept(db: Session, concept_id: int) -> ReferenceConcept:
    db_concept = get_concept(db, concept_id)
    db.delete(db_concept)
    db.commit()
    return db_concept
