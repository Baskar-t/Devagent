from datetime import datetime
from sqlalchemy.orm import Session
from app.models.project import Project
from app.models.project_file import ProjectFile

def create_project(db: Session, user_id: int, name: str, description: str = ""):
    project = Project(user_id=user_id, name=name, description=description, created_at=datetime.utcnow())
    db.add(project)
    db.commit()
    db.refresh(project)
    return project

def get_project(db: Session, project_id: int, user_id: int):
    return db.query(Project).filter(Project.id == project_id, Project.user_id == user_id).first()

def get_project_by_id(db: Session, project_id: int):
    return db.query(Project).filter(Project.id == project_id).first()

def list_projects_for_user(db: Session, user_id: int):
    return db.query(Project).filter(Project.user_id == user_id).order_by(Project.created_at.desc()).all()

def save_project_file(db: Session, project_id: int, path: str, content: str):
    row = db.query(ProjectFile).filter(ProjectFile.project_id == project_id, ProjectFile.path == path).first()
    if row:
        row.content = content
        row.updated_at = datetime.utcnow()
    else:
        row = ProjectFile(
            project_id=project_id,
            path=path,
            content=content,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(row)
    db.commit()
    db.refresh(row)
    return row

def list_project_files(db: Session, project_id: int):
    return db.query(ProjectFile).filter(ProjectFile.project_id == project_id).order_by(ProjectFile.path.asc()).all()
