import json
import os
from typing import Optional, Dict, Any

class CuratedDataClient:
    def __init__(self):
        self.data_path = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sourcing.json')
        self._data = self._load_data()

    def _load_data(self) -> Dict[str, Any]:
        if os.path.exists(self.data_path):
            with open(self.data_path, 'r') as f:
                return json.load(f)
        return {}

    def get_product_by_upc(self, upc: str) -> Optional[Dict[str, Any]]:
        # Lookup by UPC
        for item in self._data.get('products', []):
            if item.get('upc') == upc:
                return item
        return None

    def get_product_by_search_term(self, term: str) -> Optional[Dict[str, Any]]:
        # Basic matching for demo purposes
        term_lower = term.lower()
        for item in self._data.get('products', []):
            if term_lower in item.get('name', '').lower() or term_lower in item.get('brand', '').lower():
                return item
        return None
