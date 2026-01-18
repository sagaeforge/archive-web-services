from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from ..database import Base

class TenderDetail(Base):
    __tablename__ = "tender_details"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id"))
    
    # Bidding Process Info
    opportunity_status = Column(String, index=True) # Open/Closed
    published_date = Column(String)
    closing_date = Column(String)
    
    # Relationship
    project = relationship("Project", back_populates="tender_detail")
