import logging
from typing import List
from app.services.llm_service import LLMService
from app.schemas import Prospect, QueryUnderstanding, ExtractedProfile

logger = logging.getLogger(__name__)


class RelevanceService:
    def __init__(self):
        self.llm_service = LLMService()
        self.min_relevance_score = 0.4

    async def filter_relevant_prospects(
        self, 
        prospects: List[Prospect], 
        understanding: QueryUnderstanding
    ) -> List[Prospect]:
        if not prospects:
            return []
        
        logger.info(f"Filtering {len(prospects)} prospects for relevance")
        
        relevant = []
        for prospect in prospects:
            score = await self._calculate_relevance(prospect, understanding)
            if score >= self.min_relevance_score:
                relevant.append(prospect)
                logger.debug(f"Prospect '{prospect.name}' relevance: {score:.2f} - INCLUDED")
            else:
                logger.debug(f"Prospect '{prospect.name}' relevance: {score:.2f} - FILTERED OUT")
        
        logger.info(f"After relevance filtering: {len(relevant)} prospects")
        return relevant

    async def _calculate_relevance(self, prospect: Prospect, understanding: QueryUnderstanding) -> float:
        profile_data = {
            "name": prospect.name,
            "platform": ", ".join(set(sl.platform for sl in prospect.social_link)),
            "bio": self._extract_bio_from_links(prospect.social_link),
            "location": prospect.location or "Unknown",
            "profile_url": prospect.social_link[0].link if prospect.social_link else "Unknown"
        }
        
        location_parts = []
        if understanding.location.get("city"):
            location_parts.append(understanding.location["city"])
        if understanding.location.get("state"):
            location_parts.append(understanding.location["state"])
        if understanding.location.get("country"):
            location_parts.append(understanding.location["country"])
        location_str = ", ".join(location_parts) if location_parts else "Unknown"
        
        query = f"{understanding.interest} {understanding.audience} in {location_str}"
        
        score = await self.llm_service.classify_relevance(query, profile_data)
        return score

    def _extract_bio_from_links(self, social_links: List) -> str:
        bios = []
        for link in social_links:
            if link.platform not in ["Email", "Phone", "WhatsApp"]:
                bios.append(f"{link.platform}: {link.link}")
        return " | ".join(bios) if bios else "No bio available"

    def quick_relevance_check(self, prospect: Prospect, understanding: QueryUnderstanding) -> float:
        score = 0.0
        
        name_lower = prospect.name.lower()
        location_lower = (prospect.location or "").lower()
        interest_lower = understanding.interest.lower()
        audience_lower = understanding.audience.lower()
        city = (understanding.location.get("city") or "").lower()
        country = (understanding.location.get("country") or "").lower()
        
        platforms = [sl.platform for sl in prospect.social_link]
        
        if interest_lower in name_lower or interest_lower in audience_lower:
            score += 0.2
        
        if city and city in location_lower:
            score += 0.3
        elif country and country in location_lower:
            score += 0.2
        
        platform_bonus = {
            "LinkedIn": 0.15,
            "X": 0.1,
            "YouTube": 0.1,
            "Instagram": 0.05,
            "Facebook": 0.05,
            "Threads": 0.05,
        }
        
        for platform in platforms:
            score += platform_bonus.get(platform, 0)
        
        has_contact = any(sl.platform in ["Email", "Phone", "WhatsApp"] for sl in prospect.social_link)
        if has_contact:
            score += 0.1
        
        return min(score, 1.0)