from datetime import datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field

class TenderDetailItem(BaseModel):
    """
    Bidding process information (Temporal state).
    """
    opportunity_status: Optional[str] = Field(None, description="Open, Closed (Bidding Status)")
    published_date: Optional[str] = Field(None, description="Published Date")
    closing_date: Optional[str] = Field(None, description="Closing Date")


class ProjectItem(BaseModel):
    """
    Core Project Information (Asset state).
    """
    # Identification
    id: Optional[str] = Field(None, description="Internal Unique Identifier") 
    external_reference_id: Optional[str] = Field(None, description="External Identifier")
    tender_id: Optional[str] = Field(None, description="Alias (Deprecated)") 
    
    source: str = Field("GeBIZ", description="Source System")
    country: str = Field("SG", description="Country Code")
    
    # Core Info
    title: Optional[str] = Field(None, description="Project Name")
    description: Optional[str] = Field(None, description="Summary")
    category: Optional[str] = Field(None, description="Project Category")
    
    # Project Status (The 'Asset' status)
    status: Optional[str] = Field(None, description="Awarded, Pending Award, etc.")
    
    # Stakeholders
    client: Optional[str] = Field(None, description="Client/Agency")
    agency: Optional[str] = Field(None, description="Agency Name")
    consultant: Optional[str] = Field(None, description="Consultant")
    contractor: Optional[str] = Field(None, description="Builder/Contractor (Awarded To)")
    supplier_name: Optional[str] = Field(None, description="Supplier Name")
    
    # Project Value / Schedule
    value: Optional[str] = Field(None, description="Awarded Amount / Contract Sum")
    awarded_amount: Optional[str] = Field(None, description="Awarded Amount")
    award_date: Optional[str] = Field(None, description="Award Date")
    completion_date: Optional[str] = Field(None, description="Completion Date")

    # Tender / Bidding Info
    tender_detail: Optional[TenderDetailItem] = Field(default_factory=TenderDetailItem)

    # Analysis
    key_issues: Optional[str] = Field(None, description="Key Issues")
    created_at: Optional[datetime] = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = Field(None)
    
    # Resources
    documents: List[str] = Field(default_factory=list, description="List of attached documents")
    source_url: Optional[str] = Field(None, description="Original URL")
    raw_data: Optional[Dict[str, Any]] = Field(None, description="Full JSON/HTML dump")
    data_source: Optional[str] = Field(None, description="Origin: web-only, api, or web+api")
    
    extra_data: Optional[Dict[str, Any]] = Field(None, description="Any other fields")
    
    class Config:
        arbitrary_types_allowed = True
