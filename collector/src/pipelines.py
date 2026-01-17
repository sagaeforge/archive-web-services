import requests
from itemadapter import ItemAdapter

class CollectorPipeline:
    def __init__(self, api_url):
        self.api_url = api_url

    @classmethod
    def from_crawler(cls, crawler):
        # Allow overriding API URL from settings
        return cls(
            api_url=crawler.settings.get('STORAGE_API_URL', 'http://127.0.0.1:8000/projects/')
        )

    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        data = adapter.asdict()
        
        # Ensure list fields are lists
        if 'documents' in data and data['documents'] is None:
             data['documents'] = []
             
        # Basic cleaning: strip whitespace from string fields
        for key, value in data.items():
            if isinstance(value, str):
                data[key] = value.strip()
        
        try:
            # Send to Storage API (Load)
            response = requests.post(self.api_url, json=data, timeout=5)
            response.raise_for_status()
            spider.logger.debug(f"Successfully loaded item {data.get('project_id')} into Storage")
        except requests.exceptions.RequestException as e:
            error_msg = f"Failed to load item to Storage: {e}"
            if hasattr(e, 'response') and e.response is not None:
                error_msg += f" | Body: {e.response.text}"
            spider.logger.error(error_msg)
            # We don't drop the item here, so it still flows through other pipelines if any
            
        return item
