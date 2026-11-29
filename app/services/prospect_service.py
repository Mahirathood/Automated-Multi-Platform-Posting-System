import logging
from typing import List, Optional
from app.services.query_service import QueryService
from app.services.search_service import SearchService
from app.services.profile_extractor import ProfileExtractor
from app.services.deduplication_service import DeduplicationService
from app.services.relevance_service import RelevanceService
from app.schemas import ProspectDiscoveryRequest, ProspectDiscoveryResponse, Prospect, QueryUnderstanding

logger = logging.getLogger(__name__)


class ProspectService:
    def __init__(self):
        self.query_service = QueryService()
        self.search_service = SearchService()
        self.profile_extractor = ProfileExtractor()
        self.deduplication_service = DeduplicationService()
        self.relevance_service = RelevanceService()

    async def discover_prospects(self, request: ProspectDiscoveryRequest) -> ProspectDiscoveryResponse:
        logger.info(f"Starting prospect discovery for query: {request.query}")
        
        understanding = await self.query_service.understand_query(request.query)
        if not understanding:
            logger.error("Failed to understand query")
            return ProspectDiscoveryResponse(
                success=False,
                query=request.query,
                total_prospects=0,
                prospects=[]
            )
        
        try:
            search_results = await self.search_service.search_all_platforms(understanding)
            
            all_profiles = []
            for platform, results in search_results.items():
                profiles = await self.profile_extractor.extract_profiles(results, platform)
                all_profiles.extend(profiles)
            
            logger.info(f"Extracted {len(all_profiles)} profiles total")
            
            if not all_profiles:
                return ProspectDiscoveryResponse(
                    success=True,
                    query=request.query,
                    total_prospects=0,
                    prospects=[]
                )
            
            prospects = self.deduplication_service.deduplicate(all_profiles)
            
            filtered_prospects = await self.relevance_service.filter_relevant_prospects(prospects, understanding)
            
            return ProspectDiscoveryResponse(
                success=True,
                query=request.query,
                total_prospects=len(filtered_prospects),
                prospects=filtered_prospects
            )
        finally:
            await self.search_service.close_all()
            await self.profile_extractor.close()