# Profile CRUD

from sqlalchemy.orm import Session

from backend.database.database_models import CandidateDB


def create_candidate(db: Session, candidate: CandidateDB):
    db.add(candidate)
    db.commit()
    db.refresh(candidate)
    return candidate


def get_candidate(db: Session, candidate_id: int):
    return db.query(CandidateDB).filter(
        CandidateDB.id == candidate_id
    ).first()


def get_candidate_by_email(db: Session, email: str):
    return db.query(CandidateDB).filter(
        CandidateDB.email == email
    ).first()


def update_candidate(db: Session, candidate: CandidateDB):
    db.commit()
    db.refresh(candidate)
    return candidate


def delete_candidate(db: Session, candidate: CandidateDB):
    db.delete(candidate)
    db.commit()
