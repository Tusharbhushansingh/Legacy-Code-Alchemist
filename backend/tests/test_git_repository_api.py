import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.dependencies import get_db
from app.database import Base
from app.main import app
from app.models.git_repository import GitRepository
from app.models.project import Project


SQLALCHEMY_DATABASE_URL = "sqlite://"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


@pytest.fixture()
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db

        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


def create_project(client):
    response = client.post(
        "/projects",
        json={
            "name": "Inventory Modernization",
            "repository_url": None
        }
    )

    return response.json()["id"]


def test_create_repository_for_existing_project(client):
    project_id = create_project(client)

    response = client.post(
        f"/projects/{project_id}/repositories",
        json={
            "name": "Inventory Repository",
            "repository_url": "https://github.com/example/inventory.git",
            "default_branch": "main"
        }
    )

    data = response.json()

    assert response.status_code == 200
    assert data["id"] == 1
    assert data["project_id"] == project_id
    assert data["name"] == "Inventory Repository"
    assert data["repository_url"] == "https://github.com/example/inventory.git"
    assert data["provider"] == "github"
    assert data["default_branch"] == "main"
    assert data["local_path"] is None
    assert data["status"] == "REGISTERED"
    assert data["created_at"] is not None
    assert data["updated_at"] is not None


def test_list_repositories_for_project(client):
    project_id = create_project(client)

    client.post(
        f"/projects/{project_id}/repositories",
        json={
            "name": "Billing Repository",
            "repository_url": "git@gitlab.com:example/billing.git"
        }
    )

    response = client.get(f"/projects/{project_id}/repositories")
    data = response.json()

    assert response.status_code == 200
    assert len(data) == 1
    assert data[0]["project_id"] == project_id
    assert data[0]["name"] == "Billing Repository"
    assert data[0]["repository_url"] == "git@gitlab.com:example/billing.git"
    assert data[0]["provider"] == "gitlab"


def test_get_repository_by_id(client):
    project_id = create_project(client)
    create_response = client.post(
        f"/projects/{project_id}/repositories",
        json={
            "name": "Order Repository",
            "repository_url": "ssh://git@bitbucket.org/example/orders.git"
        }
    )
    repository_id = create_response.json()["id"]

    response = client.get(f"/repositories/{repository_id}")

    assert response.status_code == 200
    assert response.json()["id"] == repository_id
    assert response.json()["provider"] == "bitbucket"


def test_create_repository_for_missing_project_returns_404(client):
    response = client.post(
        "/projects/999/repositories",
        json={
            "name": "Missing Project Repository",
            "repository_url": "https://github.com/example/missing.git"
        }
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Project not found"
    }


def test_get_missing_repository_returns_404(client):
    response = client.get("/repositories/999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Repository not found"
    }


def test_duplicate_repository_under_same_project_returns_409(client):
    project_id = create_project(client)
    payload = {
        "name": "Inventory Repository",
        "repository_url": "https://github.com/example/inventory.git"
    }

    client.post(
        f"/projects/{project_id}/repositories",
        json=payload
    )
    response = client.post(
        f"/projects/{project_id}/repositories",
        json=payload
    )

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Repository already exists for this project"
    }


def test_invalid_payload_returns_422(client):
    project_id = create_project(client)

    response = client.post(
        f"/projects/{project_id}/repositories",
        json={
            "name": "",
            "repository_url": "not-a-git-url",
            "default_branch": " "
        }
    )

    assert response.status_code == 422
