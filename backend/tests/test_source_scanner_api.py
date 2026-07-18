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
from app.models.source_file import SourceFile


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


def create_repository(client, project_id: int):
    response = client.post(
        f"/projects/{project_id}/repositories",
        json={
            "name": "Inventory Repository",
            "repository_url": "https://github.com/example/inventory.git"
        }
    )

    return response.json()


def mark_repository(
    repository_id: int,
    status: str,
    local_path: str | None = None
):
    db = TestingSessionLocal()

    try:
        repository = (
            db.query(GitRepository)
            .filter(GitRepository.id == repository_id)
            .first()
        )
        repository.status = status
        repository.local_path = local_path
        db.commit()

    finally:
        db.close()


def write_file(path, content: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def test_scan_missing_repository_returns_404(client):
    response = client.post("/repositories/999/scan")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Repository not found"
    }


def test_scan_repository_not_cloned_returns_409(client):
    project_id = create_project(client)
    repository = create_repository(client, project_id)

    response = client.post(f"/repositories/{repository['id']}/scan")

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Repository must be cloned before scanning"
    }


def test_scan_repository_with_missing_local_path_returns_409(client, tmp_path):
    project_id = create_project(client)
    repository = create_repository(client, project_id)
    mark_repository(
        repository["id"],
        status="CLONED",
        local_path=str(tmp_path / "missing")
    )

    response = client.post(f"/repositories/{repository['id']}/scan")

    assert response.status_code == 409
    assert response.json() == {
        "detail": "Repository local path does not exist"
    }


def test_successful_scan_stores_source_file_metadata(client, tmp_path):
    project_id = create_project(client)
    repository = create_repository(client, project_id)
    repo_root = tmp_path / "repo"
    write_file(repo_root / "QRPGLESRC" / "INVENTORY.RPGLE", "a\nb\n")
    mark_repository(
        repository["id"],
        status="CLONED",
        local_path=str(repo_root)
    )

    response = client.post(f"/repositories/{repository['id']}/scan")
    list_response = client.get(
        f"/repositories/{repository['id']}/source-files"
    )

    assert response.status_code == 200
    assert response.json() == {
        "repository_id": repository["id"],
        "project_id": project_id,
        "scanned_files_count": 1,
        "status": "SCANNED"
    }
    assert list_response.status_code == 200
    assert list_response.json()[0]["file_path"] == "QRPGLESRC/INVENTORY.RPGLE"
    assert list_response.json()[0]["file_name"] == "INVENTORY.RPGLE"
    assert list_response.json()[0]["extension"] == ".rpgle"
    assert list_response.json()[0]["source_type"] == "RPGLE"
    assert list_response.json()[0]["status"] == "DISCOVERED"


def test_scanner_detects_ibmi_extensions_case_insensitively(client, tmp_path):
    project_id = create_project(client)
    repository = create_repository(client, project_id)
    repo_root = tmp_path / "repo"
    files = {
        "program.SQLRPGLE": "SQLRPGLE",
        "legacy.Rpg": "RPG",
        "job.CLLE": "CLLE",
        "display.DSPF": "DSPF",
        "query.Sql": "SQL",
    }

    for file_name in files:
        write_file(repo_root / file_name, "line\n")

    mark_repository(
        repository["id"],
        status="CLONED",
        local_path=str(repo_root)
    )

    response = client.post(f"/repositories/{repository['id']}/scan")
    list_response = client.get(
        f"/repositories/{repository['id']}/source-files"
    )
    source_types = {
        source_file["file_name"]: source_file["source_type"]
        for source_file in list_response.json()
    }

    assert response.status_code == 200
    assert response.json()["scanned_files_count"] == len(files)
    assert source_types == files


def test_scanner_calculates_line_count_and_size_bytes(client, tmp_path):
    project_id = create_project(client)
    repository = create_repository(client, project_id)
    repo_root = tmp_path / "repo"
    file_path = repo_root / "source.cl"
    content = "first\nsecond\nthird\n"
    write_file(file_path, content)
    mark_repository(
        repository["id"],
        status="CLONED",
        local_path=str(repo_root)
    )

    client.post(f"/repositories/{repository['id']}/scan")
    list_response = client.get(
        f"/repositories/{repository['id']}/source-files"
    )
    source_file = list_response.json()[0]

    assert source_file["line_count"] == 3
    assert source_file["size_bytes"] == file_path.stat().st_size


def test_rescan_replaces_previous_source_file_rows(client, tmp_path):
    project_id = create_project(client)
    repository = create_repository(client, project_id)
    repo_root = tmp_path / "repo"
    first_file = repo_root / "first.rpgle"
    second_file = repo_root / "second.clp"
    write_file(first_file, "first\n")
    mark_repository(
        repository["id"],
        status="CLONED",
        local_path=str(repo_root)
    )

    first_response = client.post(f"/repositories/{repository['id']}/scan")
    first_file.unlink()
    write_file(second_file, "second\n")
    second_response = client.post(f"/repositories/{repository['id']}/scan")
    list_response = client.get(
        f"/repositories/{repository['id']}/source-files"
    )

    assert first_response.json()["scanned_files_count"] == 1
    assert second_response.json()["scanned_files_count"] == 1
    assert len(list_response.json()) == 1
    assert list_response.json()[0]["file_name"] == "second.clp"


def test_list_source_files_for_repository(client, tmp_path):
    project_id = create_project(client)
    repository = create_repository(client, project_id)
    repo_root = tmp_path / "repo"
    write_file(repo_root / "one.pf", "one\n")
    write_file(repo_root / "two.lf", "two\n")
    mark_repository(
        repository["id"],
        status="CLONED",
        local_path=str(repo_root)
    )
    client.post(f"/repositories/{repository['id']}/scan")

    response = client.get(f"/repositories/{repository['id']}/source-files")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_get_source_file_by_id(client, tmp_path):
    project_id = create_project(client)
    repository = create_repository(client, project_id)
    repo_root = tmp_path / "repo"
    write_file(repo_root / "printer.prtf", "print\n")
    mark_repository(
        repository["id"],
        status="CLONED",
        local_path=str(repo_root)
    )
    client.post(f"/repositories/{repository['id']}/scan")
    list_response = client.get(
        f"/repositories/{repository['id']}/source-files"
    )
    source_file_id = list_response.json()[0]["id"]

    response = client.get(f"/source-files/{source_file_id}")

    assert response.status_code == 200
    assert response.json()["id"] == source_file_id
    assert response.json()["source_type"] == "PRTF"


def test_missing_source_file_returns_404(client):
    response = client.get("/source-files/999")

    assert response.status_code == 404
    assert response.json() == {
        "detail": "Source file not found"
    }


def test_unsupported_files_are_skipped(client, tmp_path):
    project_id = create_project(client)
    repository = create_repository(client, project_id)
    repo_root = tmp_path / "repo"
    write_file(repo_root / "README.md", "notes\n")
    write_file(repo_root / ".git" / "config", "config\n")
    write_file(repo_root / "node_modules" / "module.sql", "select 1\n")
    write_file(repo_root / "valid.cmd", "CMD\n")
    mark_repository(
        repository["id"],
        status="CLONED",
        local_path=str(repo_root)
    )

    response = client.post(f"/repositories/{repository['id']}/scan")
    list_response = client.get(
        f"/repositories/{repository['id']}/source-files"
    )

    assert response.status_code == 200
    assert response.json()["scanned_files_count"] == 1
    assert list_response.json()[0]["file_name"] == "valid.cmd"
