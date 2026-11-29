import asyncio
import logging

from app.config import get_settings
from app.platforms import (
    BlueskyPlatform,
    DiscordPlatform,
    FacebookPlatform,
    LinkedInPlatform,
    MastodonPlatform,
    RedditPlatform,
    TelegramPlatform,
    TwitterPlatform,
)
from app.schemas import PlatformResult

logger = logging.getLogger(__name__)


class PostingService:
    def __init__(self):
        self.settings = get_settings()
        self.platforms = self._initialize_platforms()

    def _initialize_platforms(self) -> list:
        return [
            TwitterPlatform(),
            LinkedInPlatform(),
            FacebookPlatform(),
            RedditPlatform(),
            TelegramPlatform(),
            DiscordPlatform(),
            MastodonPlatform(),
            BlueskyPlatform(),
        ]

    async def post_to_all_platforms(self, message: str) -> list[PlatformResult]:
        tasks = [platform.post(message) for platform in self.platforms]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append(
                    PlatformResult(
                        platform=self.platforms[i].name,
                        status="failed",
                        posted_url=None,
                        public_access=False,
                        date=None,
                        time=None,
                        error=f"Exception: {result!s}"
                    )
                )
            else:
                processed_results.append(result)

        for platform in self.platforms:
            try:
                await platform.close()
            except Exception as e:
                logger.debug(f"Error closing platform {platform.name}: {e}")

        return processed_results

    def get_configured_platforms(self) -> list[str]:
        return [p.name for p in self.platforms if p._is_configured()]

    def get_all_platforms(self) -> list[str]:
        return [p.name for p in self.platforms]