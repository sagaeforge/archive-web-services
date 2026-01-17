from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Boolean
from sqlalchemy.sql import func
from ..database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    
    # Identification
    project_id = Column(String, unique=True, index=True) # Tender Ref No.
    source = Column(String, index=True) # GeBIZ, LTA, etc.
    country = Column(String, index=True) # SG, KR, etc.
    
    # Core Info
    title = Column(String)
    description = Column(Text)
    status = Column(String) # Open, Awarded, etc.
    
    # Stakeholders
    client = Column(String)
    consultant = Column(String)
    contractor = Column(String)
    
    # Analysis / Details
    key_issues = Column(Text) # LLM Extracted Summary
    value = Column(String) # Cost info
    
    # Dates
    published_date = Column(String) # Storing as string for flexibility initially, or DateTime if standardized
    closing_date = Column(String)
    completion_date = Column(String)
    award_date = Column(String)
    
    # Assets
    documents = Column(JSON) # List of URLs
    source_url = Column(String)
    raw_data = Column(JSON) # Full raw dump
    extra_data = Column(JSON) # Flexible field
    
    # System Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Processing Status
    is_processed = Column(Boolean, default=False)
    processor_notes = Column(Text)
