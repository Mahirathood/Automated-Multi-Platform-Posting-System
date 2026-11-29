import logging
from typing import List, Optional
from app.services.llm_service import LLMService
from app.schemas import QueryUnderstanding

logger = logging.getLogger(__name__)


class QueryService:
    def __init__(self):
        self.llm_service = LLMService()

    async def understand_query(self, query: str) -> Optional[QueryUnderstanding]:
        logger.info(f"Understanding query: {query}")
        understanding = await self.llm_service.understand_query(query)
        
        if understanding:
            logger.info(f"Query understood: interest={understanding.interest}, "
                       f"audience={understanding.audience}, "
                       f"location={understanding.location}")
        else:
            logger.warning("Failed to understand query via LLM, using fallback")
            understanding = self._fallback_understanding(query)
            
        return understanding

    def _fallback_understanding(self, query: str) -> QueryUnderstanding:
        query_lower = query.lower()
        
        interest_keywords = {
            "football": "Football",
            "soccer": "Football",
            "cricket": "Cricket",
            "digital marketing": "Digital Marketing",
            "marketing": "Digital Marketing",
            "startup": "Startups",
            "founder": "Startups",
            "entrepreneur": "Startups",
            "restaurant": "Restaurants",
            "food": "Restaurants",
        }
        
        interest = "General"
        for kw, interest_val in interest_keywords.items():
            if kw in query_lower:
                interest = interest_val
                break
        
        location = {"city": None, "state": None, "country": None}
        
        location_patterns = [
            ("washington dc", "Washington DC", "District of Columbia", "USA"),
            ("new york", "New York", "New York", "USA"),
            ("london", "London", None, "UK"),
            ("ahmedabad", "Ahmedabad", "Gujarat", "India"),
            ("dubai", "Dubai", None, "UAE"),
            ("usa", None, None, "USA"),
            ("uk", None, None, "UK"),
            ("india", None, None, "India"),
            ("uae", None, None, "UAE"),
        ]
        
        for pattern, city, state, country in location_patterns:
            if pattern in query_lower:
                location["city"] = city
                location["state"] = state
                location["country"] = country
                break
        
        audience = query
        target_type = "business" if any(w in query_lower for w in ["owner", "agency", "company", "business", "founder"]) else "individual"
        
        return QueryUnderstanding(
            interest=interest,
            audience=audience,
            location=location,
            target_type=target_type
        )

    def generate_search_queries(self, understanding: QueryUnderstanding, platforms: List[str]) -> dict:
        location_str = " ".join(filter(None, [
            understanding.location.get("city"),
            understanding.location.get("state"),
            understanding.location.get("country")
        ]))
        
        base_query = f"{understanding.interest} {understanding.audience}"
        if location_str:
            base_query += f" {location_str}"
        
        queries = {}
        
        if "Google" in platforms:
            queries["Google"] = base_query
        
        if "LinkedIn" in platforms:
            queries["LinkedIn"] = f"{base_query} site:linkedin.com/in OR site:linkedin.com/pub"
        
        if "X" in platforms:
            queries["X"] = f"{base_query} site:twitter.com OR site:x.com"
        
        if "YouTube" in platforms:
            queries["YouTube"] = f"{base_query} site:youtube.com/channel OR site:youtube.com/c OR site:youtube.com/@"
        
        if "Instagram" in platforms:
            queries["Instagram"] = f"{base_query} site:instagram.com"
        
        if "Facebook" in platforms:
            queries["Facebook"] = f"{base_query} site:facebook.com"
        
        if "Threads" in platforms:
            queries["Threads"] = f"{base_query} site:threads.net"
        
        if "WhatsApp" in platforms:
            queries["WhatsApp"] = f"{base_query} (wa.me OR whatsapp.com) contact"
        
        if "Email" in platforms:
            queries["Email"] = f'{base_query} "@" email contact'
        
        return queries