
import pymupdf
import pytest
from fastapi.testclient import TestClient
from main import app


client = TestClient(app)


# Mock Gemini so automated tests don't depend on Google's API.
@pytest.fixture
def mock_resume_parser(monkeypatch):

    def fake_parse_resume_text(extracted_text):
        return {
            "skills": ["Python", "FastAPI", "SQL"],
            "education": [],
            "experience": [],
            "projects": [],
            "publications": [],
            "certifications": [],
            "achievements": [],
            "extracurriculars": [],
            "interests": []
        }

    monkeypatch.setattr(
        "backend.routers.resume.parse_resume_text",
        fake_parse_resume_text
    )


# Generate a sample PDF for testing
def create_test_pdf():
    document = pymupdf.open()

    page = document.new_page()

    page.insert_text(
        (50, 50),
        "Anushka\n"
        "Education: B.Tech Information Technology\n"
        "Skills: Python, FastAPI, SQL\n"
        "Experience: Software Developer Intern"
    )

    pdf_bytes = document.tobytes()
    document.close()

    return pdf_bytes


# 1. Valid PDF upload
def test_upload_valid_resume(mock_resume_parser):
    pdf_bytes = create_test_pdf()

    response = client.post(
        "/resume/upload",
        files={
            "file": (
                "resume.pdf",
                pdf_bytes,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "resume.pdf"
    assert data["extraction_status"] == "success"
    assert "Python" in data["extracted_text"]
    assert data["page_count"] == 1

    # Verify structured profile returned by mocked parser.
    assert data["parsed_profile"]["skills"] == [
        "Python", "FastAPI", "SQL"
    ]


# 2. Invalid file extension
def test_upload_invalid_extension():
    response = client.post(
        "/resume/upload",
        files={
            "file": (
                "resume.jpg",
                b"fake image content",
                "image/jpeg"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["error"] == "INVALID_RESUME"


# 3. PDF extension but invalid PDF content
def test_upload_invalid_pdf_content():
    response = client.post(
        "/resume/upload",
        files={
            "file": (
                "resume.pdf",
                b"This is not a valid PDF",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["error"] == "INVALID_RESUME"


# 4. Empty PDF upload
def test_upload_empty_file():
    response = client.post(
        "/resume/upload",
        files={
            "file": (
                "resume.pdf",
                b"",
                "application/pdf"
            )
        }
    )

    assert response.status_code == 400
    assert response.json()["error"] == "INVALID_RESUME"


# 5. Oversized upload
def test_upload_large_file():
    large_content = b"x" * (5 * 1024 * 1024 + 1)

    response = client.post(
        "/resume/upload",
        files={
            "file": (
                "resume.pdf",
                large_content,
                "application/pdf"
            )
        }
    )

    assert response.status_code == 413
    assert response.json()["error"] == "FILE_TOO_LARGE"


# 6. Rate limiting
def test_resume_rate_limit(mock_resume_parser):
    pdf_bytes = create_test_pdf()

    # Use a separate IP to isolate rate-limit tracking.
    rate_limit_client = TestClient(
        app,
        client=("192.0.2.10", 12345)
    )

    responses = []

    for _ in range(6):
        response = rate_limit_client.post(
            "/resume/upload",
            files={
                "file": (
                    "resume.pdf",
                    pdf_bytes,
                    "application/pdf"
                )
            }
        )

        responses.append(response.status_code)

    assert responses[:5] == [200, 200, 200, 200, 200]
    assert responses[5] == 429
