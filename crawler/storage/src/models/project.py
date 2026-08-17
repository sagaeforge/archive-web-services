from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    
    # Identification
    project_id = Column(String, unique=True, index=True) # Tender Ref No.
    external_reference_id = Column(String, index=True) # External ID (e.g., from source system)
    tender_id = Column(String, index=True) # Alias for external_reference_id
    source = Column(String, index=True) # GeBIZ, LTA, BCA, etc.
    country = Column(String, index=True) # SG, KR, etc.
    agency = Column(String) # Issuing agency (e.g., BCA, LTA)
    data_source = Column(String) # Data source type (e.g., api, web, pdf)
    
    # Core Info
    title = Column(String)
    description = Column(Text)
    category = Column(String)
    
    # Project Status (Asset Status)
    # e.g. Awarded, Construction, Completed
    status = Column(String) 
    
    # Stakeholders
    client = Column(String)
    consultant = Column(String)
    contractor = Column(String) # Moved back
    supplier_name = Column(String)
    
    # Analysis / Details
    key_issues = Column(Text) 
    value = Column(String) # Estimated Cost or Contract Sum
    
    # Project Schedule / Value
    awarded_amount = Column(String)
    award_date = Column(String)
    completion_date = Column(String)
    
    # Dates (Published/Closing moved to TenderDetail)

    # Relationships
    tender_detail = relationship("TenderDetail", uselist=False, back_populates="project", cascade="all, delete-orphan")
    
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
