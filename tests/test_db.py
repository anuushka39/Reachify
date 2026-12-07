import sys
from pathlib import Path

# Add project root to Python's import path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from main import app
import uuid


client = TestClient(app)

TEST_EMAIL = f"anu-{uuid.uuid4().hex[:8]}@example.com"


def run_tests():

    candidate_id = None

    payload = {
        "name": "Anushka",
        "email": TEST_EMAIL,
        "phone": "+91-8800138038",
        "location": "New Delhi, India",
        "linkedin": "https://linkedin.com/in/anushka0309",
        "github": "https://github.com/anuushka39",
        "profile": {
            "education": [
                {
                    "degree": "B.Tech",
                    "institution": "IGDTUW",
                    "field_of_study": "Information Technology",
                    "graduation_year": 2026,
                    "cgpa": "7.5"
                }
            ],
            "experience": [],
            "projects": [
                {
                    "name": "Outlier",
                    "description": "Financial fraud detection project",
                    "technologies": ["CatBoost", "Python", "SHAP"],
                    "duration": "June 2026",
                    "link": None
                }
            ],
            "publications": [
                {
                    "title": "SecureMed",
                    "venue": "Journal of Franklin Institute",
                    "status": "Accepted",
                    "date": None,
                    "description": "Medical image encryption research"
                }
            ],
            "skills": ["Python", "FastAPI", "SQL"],
            "certifications": [],
            "achievements": [],
            "extracurriculars": [],
            "interests": ["Artificial Intelligence"]
        }
    }

    try:
        # 1. CREATE
        print("\n1. Creating candidate...")

        response = client.post("/profile/", json=payload)

        assert response.status_code == 201, response.text

        created = response.json()
        candidate_id = created["id"]

        print(f"Candidate created! ID: {candidate_id}")

        # 2. READ
        print("\n2. Retrieving candidate...")

        response = client.get(f"/profile/{candidate_id}")

        assert response.status_code == 200, response.text

        retrieved = response.json()

        assert retrieved["email"] == TEST_EMAIL
        assert set(retrieved["profile"]["skills"]) == {
            "Python", "FastAPI", "SQL"
        }

        assert retrieved["profile"]["projects"][0]["name"] == "Outlier"

        print("Candidate retrieved successfully!")

        # 3. UPDATE
        print("\n3. Updating candidate profile...")

        updated_payload = {
            **payload,
            "name": "Anushka Updated",
            "profile": {
                **payload["profile"],
                "skills": ["Python", "FastAPI", "SQL", "MySQL"],
                "interests": ["Artificial Intelligence", "Backend Development"]
            }
        }

        response = client.put(
            f"/profile/{candidate_id}",
            json=updated_payload
        )

        assert response.status_code == 200, response.text

        updated = response.json()

        assert updated["name"] == "Anushka Updated"
        assert "MySQL" in updated["profile"]["skills"]
        assert "Backend Development" in updated["profile"]["interests"]

        print("Candidate updated successfully!")

        # 4. VERIFY UPDATE
        print("\n4. Verifying updated data...")

        response = client.get(f"/profile/{candidate_id}")

        assert response.status_code == 200, response.text

        verified = response.json()

        assert "MySQL" in verified["profile"]["skills"]

        print("Updated data persisted successfully!")

        # 5. DELETE
        print("\n5. Deleting candidate...")

        response = client.delete(f"/profile/{candidate_id}")

        assert response.status_code == 204, response.text

        print("Candidate deleted successfully!")

        # 6. VERIFY DELETE
        print("\n6. Verifying deletion...")

        response = client.get(f"/profile/{candidate_id}")

        assert response.status_code == 404

        print("Deletion verified successfully!")

        print("\nALL DATABASE CRUD TESTS PASSED!")

    finally:
        # Cleanup if a test fails before reaching DELETE.
        if candidate_id is not None:
            cleanup = client.delete(f"/profile/{candidate_id}")

            if cleanup.status_code == 204:
                print("\nTest candidate cleaned up.")


if __name__ == "__main__":
    run_tests()
