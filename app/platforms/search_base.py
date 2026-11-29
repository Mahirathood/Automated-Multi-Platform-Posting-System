from abc import ABC, abstractmethod

import httpx

from app.schemas import SearchResult


class BaseSearchPlatform(ABC):
    def __init__(self, name: str):
        self.name = name
        self._client: httpx.AsyncClient | None = None
        self._limits = httpx.Limits(max_connections=10, max_keepalive_connections=5)

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=30.0,
                follow_redirects=False,
                limits=self._limits,
            )
        return self._client

    @abstractmethod
    async def search(self, query: str, location: dict, max_results: int = 10) -> list[SearchResult]:
        pass

    def _build_location_query(self, location: dict) -> str:
        parts = []
        if location.get("city"):
            parts.append(location["city"])
        if location.get("state"):
            parts.append(location["state"])
        if location.get("country"):
            parts.append(location["country"])
        return " ".join(parts)

    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None