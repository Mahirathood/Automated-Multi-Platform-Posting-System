import logging
from typing import List
from app.platforms.search_base import BaseSearchPlatform
from app.schemas import SearchResult
from app.config import get_settings

logger = logging.getLogger(__name__)


class LinkedInSearchPlatform(BaseSearchPlatform):
    def __init__(self):
        super().__init__("LinkedIn")
        self.settings = get_settings()
        self.use_serpapi = bool(self.settings.serpapi_key)

    async def search(self, query: str, location: dict, max_results: int = 10) -> List[SearchResult]:
        if self.use_serpapi:
            return await self._search_serpapi(query, location, max_results)
        else:
            return await self._search_google_site(query, location, max_results)

    async def _search_google_site(self, query: str, location: dict, max_results: int) -> List[SearchResult]:
        if not self.settings.google_search_api_key or not self.settings.google_search_cx:
            logger.warning("Google Custom Search API not configured for LinkedIn search")
            return []

        location_str = self._build_location_query(location)
        site_query = f"{query} {location_str} site:linkedin.com/in OR site:linkedin.com/pub".strip()

        params = {
            "key": self.settings.google_search_api_key,
            "cx": self.settings.google_search_cx,
            "q": site_query,
            "num": min(max_results, 10)
        }

        try:
            response = await self.client.get("https://www.googleapis.com/customsearch/v1", params=params)
            response.raise_for_status()
            data = response.json()

            results = []
            for item in data.get("items", [])[:max_results]:
                results.append(SearchResult(
                    platform="LinkedIn",
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    raw_data=item
                ))
            return results

        except Exception as e:
            logger.error(f"LinkedIn search via Google failed: {e}")
            return []

    async def _search_serpapi(self, query: str, location: dict, max_results: int) -> List[SearchResult]:
        location_str = self._build_location_query(location)
        site_query = f"{query} {location_str} site:linkedin.com/in OR site:linkedin.com/pub".strip()

        params = {
            "api_key": self.settings.serpapi_key,
            "q": site_query,
            "engine": "google",
            "num": max_results
        }

        try:
            response = await self.client.get("https://serpapi.com/search", params=params)
            response.raise_for_status()
            data = response.json()

            results = []
            for item in data.get("organic_results", [])[:max_results]:
                results.append(SearchResult(
                    platform="LinkedIn",
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    raw_data=item
                ))
            return results

        except Exception as e:
            logger.error(f"LinkedIn search via SerpAPI failed: {e}")
            return []