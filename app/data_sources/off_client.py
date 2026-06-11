import httpx
from typing import Optional, Dict, Any
from .cache import get_cache, set_cache

class OpenFoodFactsClient:
    BASE_URL = "https://world.openfoodfacts.org/api/v2/product"

    async def get_product_by_upc(self, upc: str) -> Optional[Dict[str, Any]]:
        cache_key = f"off_upc_{upc}"
        cached = get_cache(cache_key)
        if cached:
            return cached

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(f"{self.BASE_URL}/{upc}.json")
                if response.status_code == 200:
                    data = response.json()
                    if data.get('status') == 1:
                        product = data.get('product', {})
                        set_cache(cache_key, product)
                        return product
            except Exception as e:
                print(f"Error fetching OFF data: {e}")
        return None
