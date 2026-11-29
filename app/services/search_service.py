import asyncio
import logging
from typing import List, Dict
from app.platforms.google_search import GoogleSearchPlatform
from app.platforms.linkedin_search import LinkedInSearchPlatform
from app.platforms.x_search import XSearchPlatform
from app.platforms.youtube_search import YouTubeSearchPlatform
from app.platforms.instagram_search import InstagramSearchPlatform
from app.platforms.facebook_search import FacebookSearchPlatform
from app.platforms.whatsapp_search import WhatsAppSearchPlatform
from app.platforms.threads_search import ThreadsSearchPlatform
from app.platforms.email_search import EmailSearchPlatform
from app.schemas import SearchResult, QueryUnderstanding

logger = logging.getLogger(__name__)


class SearchService:
    def __init__(self):
        self.platforms = {
            "Google": GoogleSearchPlatform(),
            "LinkedIn": LinkedInSearchPlatform(),
            "X": XSearchPlatform(),
            "YouTube": YouTubeSearchPlatform(),
            "Instagram": InstagramSearchPlatform(),
            "Facebook": FacebookSearchPlatform(),
            "WhatsApp": WhatsAppSearchPlatform(),
            "Threads": ThreadsSearchPlatform(),
            "Email": EmailSearchPlatform(),
        }

    async def search_all_platforms(
        self, 
        understanding: QueryUnderstanding, 
        enabled_platforms: List[str] = None,
        max_results_per_platform: int = 10
    ) -> Dict[str, List[SearchResult]]:
        
        if enabled_platforms is None:
            enabled_platforms = list(self.platforms.keys())
        
        tasks = {}
        for platform_name in enabled_platforms:
            if platform_name in self.platforms:
                platform = self.platforms[platform_name]
                query = self._get_platform_query(platform_name, understanding)
                tasks[platform_name] = platform.search(query, understanding.location, max_results_per_platform)
        
        results = {}
        for platform_name, task in tasks.items():
            try:
                results[platform_name] = await task
                logger.info(f"Platform {platform_name}: found {len(results[platform_name])} results")
            except Exception as e:
                logger.error(f"Platform {platform_name} search failed")
                results[platform_name] = []
        
        return results

    def _get_platform_query(self, platform_name: str, understanding: QueryUnderstanding) -> str:
        location_str = " ".join(filter(None, [
            understanding.location.get("city"),
            understanding.location.get("state"),
            understanding.location.get("country")
        ]))
        
        base = f"{understanding.interest} {understanding.audience}"
        if location_str:
            base += f" {location_str}"
        
        return base

    async def close_all(self):
        for platform in self.platforms.values():
            try:
                await platform.close()
            except Exception as e:
                logger.error(f"Error closing platform {platform.name}: {e}")