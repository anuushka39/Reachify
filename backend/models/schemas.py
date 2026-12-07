from pydantic import BaseModel, Field
from typing import Literal

#we're defining the output schema, not the input schema. 
# coz to this API is PDF file, which FastAPI receives using UploadFile and File(...) in the router.
class EducationRecord(BaseModel):
    degree: str | None = None
    institution: str | None = None
    field_of_study: str | None = None
    graduation_year: int | None = None
    cgpa: str | None = None

class ExperienceRecord(BaseModel):
    job_title: str | None = None
    company: str | None = None
    duration: str | None = None
    description: str | None = None

class ProjectRecord(BaseModel):
    name: str
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)
    duration: str | None = None
    link: str | None = None

class PublicationRecord(BaseModel):
    title: str
    venue: str | None = None
    status: str | None = None
    date: str | None = None
    description: str | None = None

class CertificationRecord(BaseModel):
    name: str
    issuer: str | None = None
    date: str | None = None


class AchievementRecord(BaseModel):
    title: str
    issuer: str | None = None
    date: str | None = None
    description: str | None = None


class ExtracurricularRecord(BaseModel):
    role: str | None = None
    organization: str | None = None
    duration: str | None = None
    description: str | None = None

class CandidateProfile(BaseModel):
    education: list[EducationRecord] = Field(default_factory=list)
    experience: list[ExperienceRecord] = Field(default_factory=list)
    projects: list[ProjectRecord] = Field(default_factory=list)
    publications: list[PublicationRecord] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    certifications: list[CertificationRecord] = Field(default_factory=list)
    achievements: list[AchievementRecord] = Field(default_factory=list)
    extracurriculars: list[ExtracurricularRecord] = Field(default_factory=list)
    interests: list[str] = Field(default_factory=list)

class ResumeUploadResponse(BaseModel):
    filename: str
    message: str
    page_count: int
    extracted_text: str
    extraction_status: Literal["success", "no_text_detected"]
    warning: str | None = None
    parsed_profile: CandidateProfile

#for database
from datetime import datetime
from pydantic import EmailStr


class CandidateCreateRequest(BaseModel):
    name: str
    email: EmailStr
    phone: str | None = None
    location: str | None = None
    linkedin: str | None = None
    github: str | None = None
    profile: CandidateProfile


class CandidateResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    phone: str | None = None
    location: str | None = None
    linkedin: str | None = None
    github: str | None = None
    profile: CandidateProfile
    created_at: datetime
    updated_at: datetime

