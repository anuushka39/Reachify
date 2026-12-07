#This layer converts the Pydantic profile into relational database records and converts database records back into the API response.
#It also handles duplicate email addresses and missing candidate IDs.
from backend.models.schemas import CandidateProfile

def validate_candidate_profile(profile: CandidateProfile,) -> CandidateProfile:
    """
    Accept a Pydantic-validated candidate profile
    and return it as the canonical profile representation.
    """
    return profile


from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.models.schemas import (CandidateCreateRequest,CandidateProfile,CandidateResponse,)
from backend.models.database_models import (CandidateDB,EducationDB,ExperienceDB,ProjectDB,ProjectTechnologyDB,PublicationDB,CandidateSkillDB,CertificationDB,AchievementDB,ExtracurricularDB,CandidateInterestDB,)
from backend.repositories import candidate_repository


def _build_profile_records(profile: CandidateProfile) -> dict:
    """Convert a Pydantic profile into SQLAlchemy child records."""
    return {
        "education": [
            EducationDB(**item.model_dump())
            for item in profile.education
        ],
        "experience": [
            ExperienceDB(**item.model_dump())
            for item in profile.experience
        ],
        "projects": [
            ProjectDB(
                name=item.name,
                description=item.description,
                duration=item.duration,
                link=item.link,
                technologies=[
                    ProjectTechnologyDB(name=technology)
                    for technology in item.technologies
                ],
            )
            for item in profile.projects
        ],
        "publications": [
            PublicationDB(**item.model_dump())
            for item in profile.publications
        ],
        "skills": [
            CandidateSkillDB(name=skill)
            for skill in profile.skills
        ],
        "certifications": [
            CertificationDB(**item.model_dump())
            for item in profile.certifications
        ],
        "achievements": [
            AchievementDB(**item.model_dump())
            for item in profile.achievements
        ],
        "extracurriculars": [
            ExtracurricularDB(**item.model_dump())
            for item in profile.extracurriculars
        ],
        "interests": [
            CandidateInterestDB(name=interest)
            for interest in profile.interests
        ],
    }


def _build_response(candidate: CandidateDB) -> CandidateResponse:
    """Convert database records into the API response schema."""
    profile = CandidateProfile(
        education=[
            {
                "degree": item.degree,
                "institution": item.institution,
                "field_of_study": item.field_of_study,
                "graduation_year": item.graduation_year,
                "cgpa": item.cgpa,
            }
            for item in candidate.education
        ],
        experience=[
            {
                "job_title": item.job_title,
                "company": item.company,
                "duration": item.duration,
                "description": item.description,
            }
            for item in candidate.experience
        ],
        projects=[
            {
                "name": item.name,
                "description": item.description,
                "technologies": [
                    technology.name for technology in item.technologies
                ],
                "duration": item.duration,
                "link": item.link,
            }
            for item in candidate.projects
        ],
        publications=[
            {
                "title": item.title,
                "venue": item.venue,
                "status": item.status,
                "date": item.date,
                "description": item.description,
            }
            for item in candidate.publications
        ],
        skills=[item.name for item in candidate.skills],
        certifications=[
            {
                "name": item.name,
                "issuer": item.issuer,
                "date": item.date,
            }
            for item in candidate.certifications
        ],
        achievements=[
            {
                "title": item.title,
                "issuer": item.issuer,
                "date": item.date,
                "description": item.description,
            }
            for item in candidate.achievements
        ],
        extracurriculars=[
            {
                "role": item.role,
                "organization": item.organization,
                "duration": item.duration,
                "description": item.description,
            }
            for item in candidate.extracurriculars
        ],
        interests=[item.name for item in candidate.interests],
    )

    return CandidateResponse(
        id=candidate.id,
        name=candidate.name,
        email=candidate.email,
        phone=candidate.phone,
        location=candidate.location,
        linkedin=candidate.linkedin,
        github=candidate.github,
        profile=profile,
        created_at=candidate.created_at,
        updated_at=candidate.updated_at,
    )


def create_profile( db: Session, payload: CandidateCreateRequest,) -> CandidateResponse:
    """Create a candidate and all associated profile records."""
    candidate = CandidateDB(
        name=payload.name,
        email=str(payload.email),
        phone=payload.phone,
        location=payload.location,
        linkedin=payload.linkedin,
        github=payload.github,
        **_build_profile_records(payload.profile),
    )
    try:
        saved_candidate = candidate_repository.create_candidate(
            db, candidate
        )
    except IntegrityError as exc:
        db.rollback()
        raise ValueError(
            "A candidate with this email already exists."
        ) from exc

    return _build_response(saved_candidate)


def get_profile(db: Session,candidate_id: int,) -> CandidateResponse | None:
    candidate = candidate_repository.get_candidate_by_id(
        db, candidate_id
    )
    if candidate is None:
        return None
    return _build_response(candidate)

def update_profile( db: Session, candidate_id: int, payload: CandidateCreateRequest,) -> CandidateResponse | None:
    """Replace candidate identity and complete profile."""
    candidate = candidate_repository.get_candidate_by_id(
        db, candidate_id
    )
    if candidate is None:
        return None
    candidate.name = payload.name
    candidate.email = str(payload.email)
    candidate.phone = payload.phone
    candidate.location = payload.location
    candidate.linkedin = payload.linkedin
    candidate.github = payload.github
    #----------------------------------
    # Build new profile records
    new_records = _build_profile_records(payload.profile)

    # Remove existing child records first
    for relationship_name in new_records:
        setattr(candidate, relationship_name, [])

    # Flush deletions before inserting replacements
    db.flush()
    # Assign new child records
    # Replace all child records with the submitted profile.
    # for relationship_name, records in _build_profile_records(payload.profile).items():
    for relationship_name, records in new_records.items():    
        setattr(candidate, relationship_name, records)
    try:
        updated_candidate = candidate_repository.save_candidate(db, candidate)
    except IntegrityError as exc:
        db.rollback()
        print("ACTUAL DATABASE ERROR:", exc.orig)
        raise ValueError(
            "Database integrity error. Check server logs."
            # "A candidate with this email already exists."
        ) from exc
    return _build_response(updated_candidate)


def delete_profile(db: Session, candidate_id: int) -> bool:
    candidate = candidate_repository.get_candidate_by_id(
        db, candidate_id
    )
    if candidate is None:
        return False
    candidate_repository.delete_candidate(db, candidate)
    return True


