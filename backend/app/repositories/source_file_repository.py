from sqlalchemy.orm import Session

from app.models.source_file import SourceFile


class SourceFileRepository:

    @staticmethod
    def delete_repository_source_files(db: Session, repository_id: int):
        (
            db.query(SourceFile)
            .filter(SourceFile.repository_id == repository_id)
            .delete()
        )
        db.commit()

    @staticmethod
    def create_source_files(db: Session, source_files: list[dict]):
        rows = [
            SourceFile(**source_file)
            for source_file in source_files
        ]

        db.add_all(rows)
        db.commit()

        for row in rows:
            db.refresh(row)

        return rows

    @staticmethod
    def get_repository_source_files(db: Session, repository_id: int):
        return (
            db.query(SourceFile)
            .filter(SourceFile.repository_id == repository_id)
            .all()
        )

    @staticmethod
    def get_source_file(db: Session, source_file_id: int):
        return (
            db.query(SourceFile)
            .filter(SourceFile.id == source_file_id)
            .first()
        )
