import subprocess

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
from app.services.git_clone_service import GitCloneService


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
def client(tmp_path, monkeypatch):
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    monkeypatch.setattr(GitCloneService, "STORAGE_ROOT", tmp_path / "storage")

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


def create_repository(
    client,
    project_id: int,
    repository_url: str = "https://github.com/example/inventory.git",
    default_branch: str | None = None
):
    payload = {
        "name": "Inventory Repository",
        "repository_url": repository_url
    }

    if default_branch is not None:
        payload["default_branch"] = default_branch

    response = client.post(
        f"/projects/{project_id}/repositories",
        json=payload
    )

    return response.json()


def test_clone_missing_repository_returns_404(client):
    response = client.post("/repositories/999/clone")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Repository not found"
    }


def test_successful_clone_returns_repository_with_cloned_status(
    client,
    monkeypatch
):
    project_id = create_project(client)
    repository = create_repository(client, project_id)

    def mock_run(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 0)

    monkeypatch.setattr(subprocess, "run", mock_run)

    response = client.post(f"/repositories/{repository['id']}/clone")

    assert response.status_code == 200
    assert response.json()["status"] == "CLONED"


def test_successful_clone_stores_local_path(client, monkeypatch):
    project_id = create_project(client)
    repository = create_repository(client, project_id)

    def mock_run(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 0)

    monkeypatch.setattr(subprocess, "run", mock_run)

    response = client.post(f"/repositories/{repository['id']}/clone")

    assert response.status_code == 200
    assert response.json()["local_path"].endswith(
        f"storage\\repositories\\{project_id}\\{repository['id']}"
    ) or response.json()["local_path"].endswith(
        f"storage/repositories/{project_id}/{repository['id']}"
    )


def test_clone_with_default_branch_includes_branch_in_git_command(
    client,
    monkeypatch
):
    project_id = create_project(client)
    repository = create_repository(
        client,
        project_id,
        default_branch="develop"
    )
    commands = []

    def mock_run(command, **kwargs):
        commands.append(command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(subprocess, "run", mock_run)

    response = client.post(f"/repositories/{repository['id']}/clone")

    assert response.status_code == 200
    assert commands[0][0:6] == [
        "git",
        "clone",
        "--depth",
        "1",
        "--branch",
        "develop"
    ]


def test_existing_target_path_returns_409(client, monkeypatch):
    project_id = create_project(client)
    repository = create_repository(client, project_id)
    target_path = (
        GitCloneService.STORAGE_ROOT
        / "repositories"
        / str(project_id)
        / str(repository["id"])
    )
    target_path.mkdir(parents=True)

    def mock_run(*args, **kwargs):
        return subprocess.CompletedProcess(args[0], 0)

    monkeypatch.setattr(subprocess, "run", mock_run)

    response = client.post(f"/repositories/{repository['id']}/clone")

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Repository already cloned at target path"
    }


def test_clone_command_failure_updates_status_to_failed_and_returns_500(
    client,
    monkeypatch
):
    project_id = create_project(client)
    repository = create_repository(client, project_id)

    def mock_run(command, **kwargs):
        raise subprocess.CalledProcessError(
            returncode=1,
            cmd=command,
            output="secret output",
            stderr="secret error"
        )

    monkeypatch.setattr(subprocess, "run", mock_run)

    response = client.post(f"/repositories/{repository['id']}/clone")
    repository_response = client.get(f"/repositories/{repository['id']}")

    assert response.status_code == 500
    assert response.json() == {
        "detail": "Git clone failed"
    }
    assert repository_response.json()["status"] == "FAILED"
