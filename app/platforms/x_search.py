import logging
from typing import List
from app.platforms.search_base import BaseSearchPlatform
from app.schemas import SearchResult
from app.config import get_settings

logger = logging.getLogger(__name__)


class XSearchPlatform(BaseSearchPlatform):
    def __init__(self):
        super().__init__("X")
        self.settings = get_settings()
        self.use_serpapi = bool(self.settings.serpapi_key)
        self.use_twitter_api = bool(self.settings.twitter_bearer_token)

    async def search(self, query: str, location: dict, max_results: int = 10) -> List[SearchResult]:
        if self.use_twitter_api:
            return await self._search_twitter_api(query, location, max_results)
        elif self.use_serpapi:
            return await self._search_serpapi(query, location, max_results)
        else:
            return await self._search_google_site(query, location, max_results)

    async def _search_twitter_api(self, query: str, location: dict, max_results: int) -> List[SearchResult]:
        location_str = self._build_location_query(location)
        full_query = f"{query} {location_str}".strip()

        headers = {
            "Authorization": f"Bearer {self.settings.twitter_bearer_token}",
        }
        params = {
            "query": full_query,
            "max_results": min(max_results, 100),
            "user.fields": "username,name,location,description,public_metrics,url",
            "expansions": "author_id"
        }

        try:
            response = await self.client.get(
                "https://api.twitter.com/2/tweets/search/recent",
                headers=headers,
                params=params
            )
            response.raise_for_status()
            data = response.json()

            results = []
            users = {u["id"]: u for u in data.get("includes", {}).get("users", [])}
            
            for tweet in data.get("data", [])[:max_results]:
                author = users.get(tweet.get("author_id"), {})
                results.append(SearchResult(
                    platform="X",
                    title=f"@{author.get('username', 'unknown')}: {tweet.get('text', '')[:100]}",
                    url=f"https://twitter.com/{author.get('username', 'unknown')}/status/{tweet.get('id')}",
                    snippet=author.get("description", ""),
                    raw_data={"tweet": tweet, "author": author}
                ))
            return results

        except Exception as e:
            logger.error(f"X/Twitter API search failed: {e}")
            return []

    async def _search_google_site(self, query: str, location: dict, max_results: int) -> List[SearchResult]:
        if not self.settings.google_search_api_key or not self.settings.google_search_cx:
            logger.warning("Google Custom Search API not configured for X search")
            return []

        location_str = self._build_location_query(location)
        site_query = f"{query} {location_str} site:twitter.com OR site:x.com".strip()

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
                    platform="X",
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    raw_data=item
                ))
            return results

        except Exception as e:
            logger.error(f"X search via Google failed: {e}")
            return []

    async def _search_serpapi(self, query: str, location: dict, max_results: int) -> List[SearchResult]:
        location_str = self._build_location_query(location)
        site_query = f"{query} {location_str} site:twitter.com OR site:x.com".strip()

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
                    platform="X",
                    title=item.get("title", ""),
                    url=item.get("link", ""),
                    snippet=item.get("snippet", ""),
                    raw_data=item
                ))
            return results

        except Exception as e:
            logger.error(f"X search via SerpAPI failed: {e}")
            return []