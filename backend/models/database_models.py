#these are SQLAlchemy models, not Pydantic schemas. They have different jobs:
#- Pydantic: validates incoming and outgoing data.
#- SQLAlchemy: defines database tables and relationships.
from datetime import datetime
from sqlalchemy import ( String, Integer, Text, DateTime, ForeignKey, UniqueConstraint, func,)
from sqlalchemy.orm import Mapped, mapped_column, relationship
from backend.database.connection import Base

class CandidateDB(Base):
    __tablename__ = "candidates"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    phone: Mapped[str | None] = mapped_column(String(30))
    location: Mapped[str | None] = mapped_column(String(150))
    linkedin: Mapped[str | None] = mapped_column(String(255))
    github: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )

    education: Mapped[list["EducationDB"]] = relationship(
        back_populates="candidate", cascade="all, delete-orphan"
    )
    experience: Mapped[list["ExperienceDB"]] = relationship(
        back_populates="candidate", cascade="all, delete-orphan"
    )
    projects: Mapped[list["ProjectDB"]] = relationship(
        back_populates="candidate", cascade="all, delete-orphan"
    )
    publications: Mapped[list["PublicationDB"]] = relationship(
        back_populates="candidate", cascade="all, delete-orphan"
    )
    skills: Mapped[list["CandidateSkillDB"]] = relationship(
        back_populates="candidate", cascade="all, delete-orphan"
    )
    certifications: Mapped[list["CertificationDB"]] = relationship(
        back_populates="candidate", cascade="all, delete-orphan"
    )
    achievements: Mapped[list["AchievementDB"]] = relationship(
        back_populates="candidate", cascade="all, delete-orphan"
    )
    extracurriculars: Mapped[list["ExtracurricularDB"]] = relationship(
        back_populates="candidate", cascade="all, delete-orphan"
    )
    interests: Mapped[list["CandidateInterestDB"]] = relationship(
        back_populates="candidate", cascade="all, delete-orphan"
    )


class EducationDB(Base):
    __tablename__ = "education"
    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True
    )
    degree: Mapped[str | None] = mapped_column(String(150))
    institution: Mapped[str | None] = mapped_column(String(255))
    field_of_study: Mapped[str | None] = mapped_column(String(150))
    graduation_year: Mapped[int | None] = mapped_column(Integer)
    cgpa: Mapped[str | None] = mapped_column(String(20))
    candidate: Mapped["CandidateDB"] = relationship(back_populates="education")


class ExperienceDB(Base):
    __tablename__ = "experience"
    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True
    )
    job_title: Mapped[str | None] = mapped_column(String(150))
    company: Mapped[str | None] = mapped_column(String(255))
    duration: Mapped[str | None] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text)
    candidate: Mapped["CandidateDB"] = relationship(back_populates="experience")


class ProjectDB(Base):
    __tablename__ = "projects"
    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    duration: Mapped[str | None] = mapped_column(String(100))
    link: Mapped[str | None] = mapped_column(String(500))
    candidate: Mapped["CandidateDB"] = relationship(back_populates="projects")
    technologies: Mapped[list["ProjectTechnologyDB"]] = relationship(
        back_populates="project", cascade="all, delete-orphan"
    )


class ProjectTechnologyDB(Base):
    __tablename__ = "project_technologies"
    id: Mapped[int] = mapped_column(primary_key=True)
    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    project: Mapped["ProjectDB"] = relationship(back_populates="technologies")
    __table_args__ = (
        UniqueConstraint("project_id", "name", name="uq_project_technology"),
    )


class PublicationDB(Base):
    __tablename__ = "publications"
    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    venue: Mapped[str | None] = mapped_column(String(255))
    status: Mapped[str | None] = mapped_column(String(80))
    date: Mapped[str | None] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(Text)
    candidate: Mapped["CandidateDB"] = relationship(back_populates="publications")


class CandidateSkillDB(Base):
    __tablename__ = "candidate_skills"
    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    candidate: Mapped["CandidateDB"] = relationship(back_populates="skills")
    __table_args__ = (
        UniqueConstraint("candidate_id", "name", name="uq_candidate_skill"),
    )


class CertificationDB(Base):
    __tablename__ = "certifications"
    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    issuer: Mapped[str | None] = mapped_column(String(255))
    date: Mapped[str | None] = mapped_column(String(80))
    candidate: Mapped["CandidateDB"] = relationship(back_populates="certifications")


class AchievementDB(Base):
    __tablename__ = "achievements"
    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    issuer: Mapped[str | None] = mapped_column(String(255))
    date: Mapped[str | None] = mapped_column(String(80))
    description: Mapped[str | None] = mapped_column(Text)
    candidate: Mapped["CandidateDB"] = relationship(back_populates="achievements")


class ExtracurricularDB(Base):
    __tablename__ = "extracurriculars"
    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True
    )
    role: Mapped[str | None] = mapped_column(String(150))
    organization: Mapped[str | None] = mapped_column(String(255))
    duration: Mapped[str | None] = mapped_column(String(100))
    description: Mapped[str | None] = mapped_column(Text)
    candidate: Mapped["CandidateDB"] = relationship(
        back_populates="extracurriculars"
    )


class CandidateInterestDB(Base):
    __tablename__ = "candidate_interests"
    id: Mapped[int] = mapped_column(primary_key=True)
    candidate_id: Mapped[int] = mapped_column(
        ForeignKey("candidates.id", ondelete="CASCADE"), index=True
    )
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    candidate: Mapped["CandidateDB"] = relationship(back_populates="interests")
    __table_args__ = (
        UniqueConstraint("candidate_id", "name", name="uq_candidate_interest"),
    )
