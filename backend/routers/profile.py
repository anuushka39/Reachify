from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.models.schemas import (CandidateProfile,CandidateCreateRequest,CandidateResponse,)
from backend.services import profile_service

from backend.models.schemas import CandidateProfile
from backend.services.profile_service import validate_candidate_profile

router = APIRouter(prefix="/profile",tags=["Candidate Profile"],)

# Feature 4: Validate an edited profile without saving it
@router.post("/validate", response_model=CandidateProfile)
async def validate_profile(profile: CandidateProfile):
    """
    Receive a manually edited candidate profile
    and return the validated profile.
    """
    return validate_candidate_profile(profile)

# Feature 5: Create and persist a candidate profile.
@router.post("/",response_model=CandidateResponse,status_code=status.HTTP_201_CREATED,)
def create_profile(payload: CandidateCreateRequest,db: Session = Depends(get_db),):
    try:
        return profile_service.create_profile(db, payload)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc),
        ) from exc


# Retrieve a saved candidate profile.
@router.get("/{candidate_id}", response_model=CandidateResponse)
def get_profile(candidate_id: int,db: Session = Depends(get_db),):
    candidate = profile_service.get_profile(db, candidate_id)
    if candidate is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Candidate profile not found.",)
    return candidate

# Replace the complete candidate profile.
@router.put("/{candidate_id}", response_model=CandidateResponse)
def update_profile( candidate_id: int, payload: CandidateCreateRequest, db: Session = Depends(get_db),):
    try:
        candidate = profile_service.update_profile(db, candidate_id, payload)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT,detail=str(exc),) from exc
    if candidate is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Candidate profile not found.",)
    return candidate

# Delete a candidate and their associated profile records.
@router.delete("/{candidate_id}",status_code=status.HTTP_204_NO_CONTENT,)
def delete_profile(candidate_id: int,db: Session = Depends(get_db),):
    deleted = profile_service.delete_profile(db, candidate_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Candidate profile not found.",)
    return Response(status_code=status.HTTP_204_NO_CONTENT)