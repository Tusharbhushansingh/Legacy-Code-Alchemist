import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.dependencies import get_db
from app.database import Base
from app.main import app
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


def test_create_project(client):
    response = client.post(
        "/projects",
        json={
            "name": "Inventory Modernization",
            "repository_url": "https://github.com/example/inventory"
        }
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": 1,
        "name": "Inventory Modernization",
        "repository_url": "https://github.com/example/inventory"
    }


def test_get_projects_returns_project_list(client):
    client.post(
        "/projects",
        json={
            "name": "Billing System",
            "repository_url": "https://github.com/example/billing"
        }
    )

    response = client.get("/projects")

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": 1,
            "name": "Billing System",
            "repository_url": "https://github.com/example/billing"
        }
    ]


def test_get_project_returns_existing_project(client):
    create_response = client.post(
        "/projects",
        json={
            "name": "Order Processing",
            "repository_url": None
        }
    )
    project_id = create_response.json()["id"]

    response = client.get(f"/projects/{project_id}")

    assert response.status_code == 200
    assert response.json() == {
        "id": project_id,
        "name": "Order Processing",
        "repository_url": None
    }


def test_get_project_returns_404_when_project_does_not_exist(client):
    response = client.get("/projects/999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Project not found"
    }
