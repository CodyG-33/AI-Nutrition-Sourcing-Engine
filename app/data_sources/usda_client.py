import httpx
import os
from typing import Optional, Dict, Any
from .cache import get_cache, set_cache

# USDA API Key should ideally be in environment variable, default to DEMO_KEY
USDA_API_KEY = os.environ.get("USDA_API_KEY", "DEMO_KEY")

class USDAClient:
    BASE_URL = "https://api.nal.usda.gov/fdc/v1"

    async def get_food_by_fdc_id(self, fdc_id: str) -> Optional[Dict[str, Any]]:
        cache_key = f"usda_fdc_{fdc_id}"
        cached = get_cache(cache_key)
        if cached:
            return cached

        async with httpx.AsyncClient() as client:
            try:
                response = await client.get(
                    f"{self.BASE_URL}/food/{fdc_id}",
                    params={"api_key": USDA_API_KEY}
                )
                if response.status_code == 200:
                    data = response.json()
                    set_cache(cache_key, data)
                    return data
            except Exception as e:
                print(f"Error fetching USDA data: {e}")
        return None
