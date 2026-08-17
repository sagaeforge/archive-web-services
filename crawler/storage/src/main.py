from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from .database import engine, Base, get_db
from .models import project, tender_detail
from pydantic import BaseModel
from typing import Optional, List, Any

from .api import dev, files

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Construction Data Storage API")
app.include_router(dev.router)
app.include_router(files.router)

# Pydantic model for validation
class TenderDetailCreate(BaseModel):
    opportunity_status: Optional[str] = None
    published_date: Optional[str] = None
    closing_date: Optional[str] = None

class ProjectCreate(BaseModel):
    project_id: Optional[str] = None  # Made optional, will be auto-generated
    external_reference_id: Optional[str] = None  # Added for compatibility
    tender_id: Optional[str] = None  # Alias for external_reference_id
    agency: Optional[str] = None  # Added for GeBIZ
    data_source: Optional[str] = None  # Added for tracking
    
    source: str
    country: str
    title: Optional[str] = None
    description: Optional[str] = None
    category: Optional[str] = None
    
    status: Optional[str] = None # Awarded, Pending, etc.
    
    client: Optional[str] = None
    consultant: Optional[str] = None
    contractor: Optional[str] = None
    
    key_issues: Optional[str] = None
    value: Optional[str] = None
    
    awarded_amount: Optional[str] = None
    award_date: Optional[str] = None
    completion_date: Optional[str] = None

    tender_detail: Optional[TenderDetailCreate] = None
    
    documents: Optional[List[str]] = []
    source_url: Optional[str] = None
    raw_data: Optional[Any] = None
    extra_data: Optional[Any] = None

@app.post("/projects/")
def create_project(item: ProjectCreate, db: Session = Depends(get_db)):
    import hashlib
    
    # Auto-generate project_id if not provided
    if not item.project_id:
        # Use external_reference_id, tender_id, or generate from title+source
        if item.external_reference_id:
            item.project_id = item.external_reference_id
        elif item.tender_id:
            item.project_id = item.tender_id
        elif item.title:
            # Generate hash from title + source
            hash_input = f"{item.source}_{item.title}_{item.country}".encode()
            item.project_id = hashlib.md5(hash_input).hexdigest()[:16]
        else:
            # Last resort: random ID
            import uuid
            item.project_id = str(uuid.uuid4())[:16]
    
    # Check if exists
    db_project = db.query(project.Project).filter(project.Project.project_id == item.project_id).first()
    
    if db_project:
        # Update existing
        # 1. Update Project fields
        project_data = item.dict(exclude={'tender_detail'}, exclude_unset=True)
        for key, value in project_data.items():
            setattr(db_project, key, value)
            
        # 2. Update TenderDetail
        if item.tender_detail:
            if db_project.tender_detail:
                # Update existing detail
                for k, v in item.tender_detail.dict(exclude_unset=True).items():
                    setattr(db_project.tender_detail, k, v)
            else:
                # Create new detail
                new_detail = tender_detail.TenderDetail(**item.tender_detail.dict())
                db_project.tender_detail = new_detail
                
        db.commit()
        db.refresh(db_project)
        return {
            "status": "updated", 
            "internal_id": db_project.id,
            "external_id": db_project.project_id
        }
    else:
        # Create new
        project_data = item.dict(exclude={'tender_detail'})
        new_project = project.Project(**project_data)
        
        if item.tender_detail:
            new_detail = tender_detail.TenderDetail(**item.tender_detail.dict())
            new_project.tender_detail = new_detail
            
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
    return db.query(project.Project).options(joinedload(project.Project.tender_detail)).offset(skip).limit(limit).all()

@app.get("/projects/{project_id}")
def get_project(project_id: str, db: Session = Depends(get_db)):
    p = db.query(project.Project).options(joinedload(project.Project.tender_detail)).filter(project.Project.project_id == project_id).first()
    if not p and project_id.isdigit():
        p = db.query(project.Project).options(joinedload(project.Project.tender_detail)).filter(project.Project.id == int(project_id)).first()
    return p

@app.get("/health")
def health_check():
    return {"status": "ok"}
