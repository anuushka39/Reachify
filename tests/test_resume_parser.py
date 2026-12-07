import json
import pytest
from backend.models.schemas import CandidateProfile
from backend.services import resume_parser


SAMPLE_PROFILE = {
    "education": [
        {
            "degree": "B.Tech",
            "institution": "Example University",
            "field_of_study": "Information Technology",
            "graduation_year": 2026,
        }
    ],
    "experience": [
        {
            "job_title": "Software Developer Intern",
            "company": "ABC Technologies",
            "duration": "June 2025 - August 2025",
            "description": "Developed REST APIs using Python and FastAPI.",
        },
        {
            "job_title": "Data Analyst Intern",
            "company": "XYZ Solutions",
            "duration": "January 2024 - March 2024",
            "description": "Analysed customer data.",
        },
    ],
    "skills": ["Python", "FastAPI", "SQL"],
    "interests": ["Artificial Intelligence"],
    "projects": [
    {
        "name": "Outlier - Financial Fraud Detection",
        "description": "Fraud detection on 6.3M transactions.",
        "technologies": ["CatBoost", "SHAP", "Python"],
        "duration": "June 2026",
        "link": None
    }
],
"publications": [
    {
        "title": "SecureMed: Medical Image Encryption Algorithm",
        "venue": "Journal of Franklin Institute; Netcrypt'26",
        "status": "Accepted",
        "date": None,
        "description": "A five-stage encryption framework for secure IoMT communication."
    }
],
"certifications": [],
"achievements": [
    {
        "title": "Peer Reviewer",
        "issuer": "Franklin Open (Elsevier)",
        "date": "June 2026",
        "description": "Reviewed research manuscripts in ML, Medical Imaging and Explainable AI."
    }
],
"extracurriculars": [
    {
        "role": "Mentor",
        "organization": "Desh Ke Mentor",
        "duration": None,
        "description": "Guided four government school students."
    }
],
}


class FakeResponse:
    def __init__(self, text):
        self.text = text


class FakeModels:
    def __init__(self, response_text):
        self.response_text = response_text
        self.received_contents = None
        self.received_config = None

    def generate_content(self, **kwargs):
        self.received_contents = kwargs["contents"]
        self.received_config = kwargs["config"]
        return FakeResponse(self.response_text)


class FakeClient:
    def __init__(self, response_text):
        self.models = FakeModels(response_text)


def test_successful_resume_parsing(monkeypatch):
    fake_client = FakeClient(json.dumps(SAMPLE_PROFILE))

    monkeypatch.setattr(
        resume_parser,
        "get_gemini_client",
        lambda: fake_client,
    )

    result = resume_parser.parse_resume_text(
        "Example resume text"
    )

    expected = CandidateProfile.model_validate(SAMPLE_PROFILE).model_dump()

    assert result == expected
    assert result["skills"] == ["Python", "FastAPI", "SQL"]
    assert result["education"][0]["degree"] == "B.Tech"
    assert result["education"][0]["institution"] == "Example University"
    assert result["education"][0]["graduation_year"] == 2026
    assert result["experience"][0]["company"] == "ABC Technologies"
    assert result["experience"][1]["company"] == "XYZ Solutions"
    assert result["interests"] == ["Artificial Intelligence"]
    assert result["publications"][0]["status"] == "Accepted"
    assert result["projects"][0]["name"] == "Outlier - Financial Fraud Detection"
    assert result["certifications"] == []
    assert result["achievements"][0]["title"] == "Peer Reviewer"
    assert result["extracurriculars"][0]["role"] == "Mentor"


def test_empty_resume_does_not_call_gemini(monkeypatch):
    def should_not_be_called():
        raise AssertionError("Gemini should not be called")

    monkeypatch.setattr(
        resume_parser,
        "get_gemini_client",
        should_not_be_called,
    )
    result = resume_parser.parse_resume_text("")
    assert result == CandidateProfile().model_dump()


def test_missing_sections_return_empty_lists(monkeypatch):
    profile = {
        "education": [],
        "experience": [],
        "skills": ["Python"],
        "interests": [],
    }

    fake_client = FakeClient(json.dumps(profile))

    monkeypatch.setattr(
        resume_parser,
        "get_gemini_client",
        lambda: fake_client,
    )

    result = resume_parser.parse_resume_text("Skills: Python")

    assert result["skills"] == ["Python"]
    assert result["education"] == []
    assert result["experience"] == []
    assert result["interests"] == []


def test_invalid_gemini_json_raises_error(monkeypatch):
    fake_client = FakeClient("This is not valid JSON")

    monkeypatch.setattr(
        resume_parser,
        "get_gemini_client",
        lambda: fake_client,
    )

    with pytest.raises(RuntimeError):
        resume_parser.parse_resume_text("Some resume text")


def test_gemini_failure_raises_error(monkeypatch):
    class BrokenModels:
        def generate_content(self, **kwargs):
            raise ValueError("API unavailable")

    class BrokenClient:
        models = BrokenModels()

    monkeypatch.setattr(
        resume_parser,
        "get_gemini_client",
        lambda: BrokenClient(),
    )

    with pytest.raises(RuntimeError):
        resume_parser.parse_resume_text("Some resume text")


def test_non_string_input_returns_empty_profile():
    result = resume_parser.parse_resume_text(None)

    assert result == CandidateProfile().model_dump()
