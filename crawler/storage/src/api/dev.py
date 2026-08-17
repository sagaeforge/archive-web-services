from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db, Base, engine
from ..models import project

router = APIRouter(
    prefix="/dev",
    tags=["development"]
)

@router.delete("/projects")
def flush_projects(db: Session = Depends(get_db)):
    """
    WARNING: This deletes ALL projects from the database.
    Use only for development and testing.
    """
    try:
        # Delete all rows
        num_deleted = db.query(project.Project).delete()
        db.commit()
        return {"status": "success", "message": f"Deleted {num_deleted} projects"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
