from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from .models import project
from pydantic import BaseModel
from typing import Optional, List, Any

from .api import dev, files

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Construction Data Storage API")
app.include_router(dev.router)
app.include_router(files.router)

# Pydantic model for validation
class ProjectCreate(BaseModel):
    project_id: str
    source: str
    country: str
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    client: Optional[str] = None
    consultant: Optional[str] = None
    contractor: Optional[str] = None
    key_issues: Optional[str] = None
    value: Optional[str] = None
    published_date: Optional[str] = None
    closing_date: Optional[str] = None
    completion_date: Optional[str] = None
    award_date: Optional[str] = None
    documents: Optional[List[str]] = []
    source_url: Optional[str] = None
    raw_data: Optional[Any] = None
    extra_data: Optional[Any] = None

@app.post("/projects/")
def create_project(item: ProjectCreate, db: Session = Depends(get_db)):
    # Check if exists
    db_project = db.query(project.Project).filter(project.Project.project_id == item.project_id).first()
    
    if db_project:
        # Update existing - simple logic for now
        for key, value in item.dict(exclude_unset=True).items():
            setattr(db_project, key, value)
        db.commit()
        db.refresh(db_project)
        return {
            "status": "updated", 
            "internal_id": db_project.id,
            "external_id": db_project.project_id
        }
    else:
        # Create new
        new_project = project.Project(**item.dict())
        db.add(new_project)
        db.commit()
        db.refresh(new_project)
        return {
            "status": "created", 
            "internal_id": new_project.id,
            "external_id": new_project.project_id
        }

@app.get("/projects/")
def list_projects(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(project.Project).offset(skip).limit(limit).all()

@app.get("/health")
def health_check():
    return {"status": "ok"}
