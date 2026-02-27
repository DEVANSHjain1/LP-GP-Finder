import googleapiclient.discovery
from src.database.cache import Cache

class GoogleSearch:
    def __init__(self, api_key, cse_id):
        self.api_key = api_key
        self.cse_id = cse_id
        self.service = googleapiclient.discovery.build("customsearch", "v1", developerKey=self.api_key)
        self.cache = Cache()

    def search(self, query):
        cached_result = self.cache.get(query)
        if cached_result:
            return cached_result

        res = self.service.cse().list(q=query, cx=self.cse_id).execute()
        items = res.get('items', [])

        self.cache.set(query, items)
        return items
