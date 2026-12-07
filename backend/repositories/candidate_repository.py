from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from backend.models.database_models import CandidateDB, ProjectDB


PROFILE_RELATIONSHIPS = (
    selectinload(CandidateDB.education),
    selectinload(CandidateDB.experience),
    selectinload(CandidateDB.projects).selectinload(ProjectDB.technologies),
    selectinload(CandidateDB.publications),
    selectinload(CandidateDB.skills),
    selectinload(CandidateDB.certifications),
    selectinload(CandidateDB.achievements),
    selectinload(CandidateDB.extracurriculars),
    selectinload(CandidateDB.interests),
)


def create_candidate(db: Session, candidate: CandidateDB) -> CandidateDB:
    db.add(candidate)
    db.commit()
    return get_candidate_by_id(db, candidate.id)


def get_candidate_by_id(
    db: Session,
    candidate_id: int,
) -> CandidateDB | None:
    statement = (
        select(CandidateDB)
        .options(*PROFILE_RELATIONSHIPS)
        .where(CandidateDB.id == candidate_id)
    )

    return db.scalar(statement)


def get_candidate_by_email(
    db: Session,
    email: str,
) -> CandidateDB | None:
    statement = select(CandidateDB).where(CandidateDB.email == email)
    return db.scalar(statement)


def save_candidate(db: Session, candidate: CandidateDB) -> CandidateDB:
    db.add(candidate)
    db.commit()
    return get_candidate_by_id(db, candidate.id)


def delete_candidate(db: Session, candidate: CandidateDB) -> None:
    db.delete(candidate)
    db.commit()