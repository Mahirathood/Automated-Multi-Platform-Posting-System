import logging
from typing import List, Optional
from app.platforms.search_base import BaseSearchPlatform
from app.schemas import SearchResult
from app.config import get_settings

logger = logging.getLogger(__name__)


class GoogleSearchPlatform(BaseSearchPlatform):
    def __init__(self):
        super().__init__("Google")
        self.settings = get_settings()
        self.use_serpapi = bool(self.settings.serpapi_key)
        self.base_url = "https://www.googleapis.com/customsearch/v1" if not self.use_serpapi else "https://serpapi.com/search"

    async def search(self, query: str, location: dict, max_results: int = 10) -> List[SearchResult]:
        if self.use_serpapi:
            return await self._search_serpapi(query, location, max_results)
        else:
            return await self._search_custom_search(query, location, max_results)

    async def _search_custom_search(self, query: str, location: dict, max_results: int) -> List[SearchResult]:
        if not self.settings.google_search_api_key or not self.settings.google_search_cx:
            logger.warning("Google Custom Search API not configured")
            return []

        location_str = self._build_location_query(location)
        full_query = f"{query} {location_str}".strip()

        params = {
            "key": self.settings.google_search_api_key,
            "cx": self.settings.google_search_cx,
            "q": full_query,
            "num": min(max_results, 10)
        }

        try:
            response = await self.client.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()

            results = []
            for item in data.get("items", [])[:max_results]:
                results.append(SearchResult(
                    platform="Google",
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    raw_data=item
                ))
            return results

        except Exception as e:
            logger.error(f"Google Custom Search failed: {e}")
            return []

    async def _search_serpapi(self, query: str, location: dict, max_results: int) -> List[SearchResult]:
        location_str = self._build_location_query(location)
        full_query = f"{query} {location_str}".strip()

        params = {
            "api_key": self.settings.serpapi_key,
            "q": full_query,
            "engine": "google",
            "num": max_results
        }

        try:
            response = await self.client.get(self.base_url, params=params)
            response.raise_for_status()
            data = response.json()

            results = []
            for item in data.get("organic_results", [])[:max_results]:
                results.append(SearchResult(
                    platform="Google",
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    raw_data=item
                ))
            return results

        except Exception as e:
            logger.error(f"SerpAPI Google search failed: {e}")
            return []