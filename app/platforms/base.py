from abc import ABC, abstractmethod
from datetime import datetime

import httpx

from app.schemas import PlatformResult


class BasePlatform(ABC):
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
    async def post(self, message: str) -> PlatformResult:
        pass

    def _create_result(
        self,
        status: str,
        posted_url: str | None = None,
        public_access: bool = False,
        error: str | None = None
    ) -> PlatformResult:
        now = datetime.now()
        return PlatformResult(
            platform=self.name,
            status=status,
            posted_url=posted_url,
            public_access=public_access,
            date=now.strftime("%Y-%m-%d"),
            time=now.strftime("%H:%M:%S"),
            error=error
        )

    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None