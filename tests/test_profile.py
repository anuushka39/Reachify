
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_validate_candidate_profile():
    payload = {
        "education": [
            {
                "degree": "B.Tech",
                "institution": "IGDTUW",
                "field_of_study": "Information Technology",
                "graduation_year": 2026,
                "cgpa": "7.5",
            }
        ],
        "experience": [],
        "projects": [
            {
                "name": "Outlier",
                "description": "Financial fraud detection project",
                "technologies": ["Python", "CatBoost", "SHAP"],
                "duration": "June 2026",
                "link": None,
            }
        ],
        "publications": [
            {
                "title": "SecureMed",
                "venue": "Journal of Franklin Institute",
                "status": "Accepted",
                "date": None,
                "description": "Medical image encryption research",
            }
        ],
        "skills": ["Python", "FastAPI"],
        "certifications": [],
        "achievements": [],
        "extracurriculars": [],
        "interests": [],
    }

    response = client.post("/profile/validate", json=payload)

    assert response.status_code == 200

    result = response.json()

    assert result["education"][0]["institution"] == "IGDTUW"
    assert result["projects"][0]["name"] == "Outlier"
    assert result["publications"][0]["status"] == "Accepted"
    assert result["skills"] == ["Python", "FastAPI"]


def test_profile_with_missing_sections():
    response = client.post(
        "/profile/validate",
        json={"skills": ["Python"]},
    )

    assert response.status_code == 200

    result = response.json()

    assert result["skills"] == ["Python"]
    assert result["education"] == []
    assert result["experience"] == []
    assert result["projects"] == []
    assert result["publications"] == []


def test_invalid_profile_returns_422():
    payload = {
        "education": [
            {
                "degree": "B.Tech",
                "graduation_year": "not-a-year",
            }
        ]
    }

    response = client.post("/profile/validate", json=payload)

    assert response.status_code == 422


def test_project_without_name_returns_422():
    payload = {
        "projects": [
            {
                "description": "A project without a name",
                "technologies": ["Python"],
            }
        ]
    }

    response = client.post("/profile/validate", json=payload)

    assert response.status_code == 422
