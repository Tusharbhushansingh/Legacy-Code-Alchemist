from fastapi import FastAPI

from app.api.git_repository_routes import router as git_repository_router
from app.api.project_routes import router as project_router
from app.api.source_file_routes import router as source_file_router

# Create the database tables
#Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="Legacy Code Alchemist",
    version="0.1.0"
)

app.include_router(project_router)
app.include_router(git_repository_router)
app.include_router(source_file_router)

@app.get("/")
def root():
    return {
        "message": "Legacy Code Alchemist API Running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }
