import scrapy

class ProjectItem(scrapy.Item):
    # Identification
    project_id = scrapy.Field()       # Unique Identifier (e.g., Tender Ref No.)
    source = scrapy.Field()           # Source System (GeBIZ, LTA, etc.)
    country = scrapy.Field()          # Country Code (SG)
    
    # Core Info
    title = scrapy.Field()            # Project Name
    description = scrapy.Field()      # Summary / Scope of Works
    status = scrapy.Field()           # Tender, Awarded, Ongoing, Completed
    
    # Stakeholders
    client = scrapy.Field()           # Owner/Agency (e.g., LTA)
    consultant = scrapy.Field()       # Designer/Engineer
    contractor = scrapy.Field()       # Builder/Main Contractor
    
    # Analysis / Details
    key_issues = scrapy.Field()       # Major challenges, constraints
    value = scrapy.Field()            # Estimated Cost / Contract Sum
    
    # Dates
    published_date = scrapy.Field()
    closing_date = scrapy.Field()
    completion_date = scrapy.Field()
    award_date = scrapy.Field()
    
    # Resources
    documents = scrapy.Field()        # List of attached documents
    source_url = scrapy.Field()       # Original URL
    raw_data = scrapy.Field()         # Full JSON/HTML dump
    
    extra_data = scrapy.Field()       # Any other fields
