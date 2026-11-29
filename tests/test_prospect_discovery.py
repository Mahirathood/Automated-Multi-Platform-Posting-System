import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.schemas import (
    ProspectDiscoveryRequest, 
    ProspectDiscoveryResponse, 
    Prospect, 
    SocialLink,
    QueryUnderstanding,
    SearchResult,
    ExtractedProfile
)
from app.services.query_service import QueryService
from app.services.deduplication_service import DeduplicationService
from app.services.profile_extractor import ProfileExtractor
from app.services.relevance_service import RelevanceService

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "endpoints" in data
    assert "prospect_discovery" in data["endpoints"]


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


def test_prospect_discovery_endpoint_validation():
    response = client.post("/prospect-discovery", json={"query": ""})
    assert response.status_code == 422


def test_prospect_discovery_valid_request():
    response = client.post("/prospect-discovery", json={
        "query": "Football lovers in Washington DC in USA"
    })
    assert response.status_code == 200
    data = response.json()
    assert "success" in data
    assert "query" in data
    assert "total_prospects" in data
    assert "prospects" in data
    assert isinstance(data["prospects"], list)


def test_prospect_discovery_schema():
    req = ProspectDiscoveryRequest(query="Football lovers in Washington DC")
    assert req.query == "Football lovers in Washington DC"


def test_query_understanding_schema():
    understanding = QueryUnderstanding(
        interest="Football",
        audience="Football lovers",
        location={"city": "Washington DC", "state": "District of Columbia", "country": "USA"},
        target_type="individual"
    )
    assert understanding.interest == "Football"
    assert understanding.location["city"] == "Washington DC"


def test_search_result_schema():
    result = SearchResult(
        platform="LinkedIn",
        title="John Smith - Football Coach",
        url="https://linkedin.com/in/johnsmith",
        snippet="Football coach in Washington DC",
        raw_data={}
    )
    assert result.platform == "LinkedIn"
    assert result.url == "https://linkedin.com/in/johnsmith"


def test_extracted_profile_schema():
    profile = ExtractedProfile(
        name="John Smith",
        platform="LinkedIn",
        profile_url="https://linkedin.com/in/johnsmith",
        location="Washington DC, USA",
        bio="Football coach with 10 years experience",
        email="john@example.com",
        phone="+1-555-123-4567",
        whatsapp="https://wa.me/15551234567",
        confidence=0.85
    )
    assert profile.name == "John Smith"
    assert profile.confidence == 0.85


def test_prospect_schema():
    prospect = Prospect(
        name="John Smith",
        location="Washington DC, USA",
        social_link=[
            SocialLink(platform="LinkedIn", link="https://linkedin.com/in/johnsmith"),
            SocialLink(platform="Email", link="mailto:john@example.com"),
            SocialLink(platform="WhatsApp", link="https://wa.me/15551234567")
        ]
    )
    assert prospect.name == "John Smith"
    assert len(prospect.social_link) == 3


def test_prospect_discovery_response_schema():
    response = ProspectDiscoveryResponse(
        success=True,
        query="Football lovers in Washington DC",
        total_prospects=1,
        prospects=[
            Prospect(
                name="John Smith",
                location="Washington DC, USA",
                social_link=[SocialLink(platform="LinkedIn", link="https://linkedin.com/in/johnsmith")]
            )
        ]
    )
    assert response.success is True
    assert response.total_prospects == 1


def test_query_service_fallback():
    service = QueryService()
    understanding = service._fallback_understanding("Football lovers in Washington DC USA")
    
    assert understanding.interest == "Football"
    assert understanding.location["city"] == "Washington DC"
    assert understanding.location["country"] == "USA"


def test_query_service_generate_search_queries():
    service = QueryService()
    understanding = QueryUnderstanding(
        interest="Football",
        audience="Football lovers",
        location={"city": "Washington DC", "state": "District of Columbia", "country": "USA"},
        target_type="individual"
    )
    
    queries = service.generate_search_queries(understanding, ["Google", "LinkedIn", "X"])
    
    assert "Google" in queries
    assert "LinkedIn" in queries
    assert "X" in queries
    assert "site:linkedin.com" in queries["LinkedIn"]
    assert "site:twitter.com" in queries["X"] or "site:x.com" in queries["X"]


def test_deduplication_service_exact_contact():
    service = DeduplicationService()
    
    profiles = [
        ExtractedProfile(
            name="John Smith",
            platform="LinkedIn",
            profile_url="https://linkedin.com/in/johnsmith",
            email="john@example.com",
            confidence=0.8
        ),
        ExtractedProfile(
            name="John Smith",
            platform="Twitter",
            profile_url="https://twitter.com/johnsmith",
            email="john@example.com",
            confidence=0.7
        ),
        ExtractedProfile(
            name="Jane Doe",
            platform="LinkedIn",
            profile_url="https://linkedin.com/in/janedoe",
            email="jane@example.com",
            confidence=0.9
        )
    ]
    
    prospects = service.deduplicate(profiles)
    
    assert len(prospects) == 2
    
    john_prospect = next(p for p in prospects if p.name == "John Smith")
    assert len(john_prospect.social_link) == 3  # LinkedIn, Twitter, Email


def test_deduplication_service_name_similarity():
    service = DeduplicationService()
    
    profiles = [
        ExtractedProfile(
            name="John Smith",
            platform="LinkedIn",
            profile_url="https://linkedin.com/in/johnsmith",
            location="Washington DC",
            confidence=0.8
        ),
        ExtractedProfile(
            name="Jon Smith",
            platform="Twitter",
            profile_url="https://twitter.com/jonsmith",
            location="Washington DC",
            confidence=0.7
        )
    ]
    
    prospects = service.deduplicate(profiles)
    
    assert len(prospects) == 1
    assert prospects[0].name == "John Smith"


def test_profile_extractor_email_extraction():
    extractor = ProfileExtractor()
    
    text = "Contact me at john.smith@example.com or call +1-555-123-4567"
    
    email = extractor._extract_email_from_snippet(text)
    phone = extractor._extract_phone_from_snippet(text)
    
    assert email == "john.smith@example.com"
    assert phone == "+1-555-123-4567"


def test_profile_extractor_whatsapp_extraction():
    extractor = ProfileExtractor()
    
    text = "Message me on WhatsApp: https://wa.me/15551234567"
    
    whatsapp = extractor._extract_whatsapp_from_content(text)
    
    assert whatsapp == "https://wa.me/15551234567"


def test_relevance_service_quick_check():
    service = RelevanceService()
    
    prospect = Prospect(
        name="John Smith",
        location="Washington DC, USA",
        social_link=[
            SocialLink(platform="LinkedIn", link="https://linkedin.com/in/johnsmith"),
            SocialLink(platform="Email", link="mailto:john@example.com")
        ]
    )
    
    understanding = QueryUnderstanding(
        interest="Football",
        audience="Football lovers",
        location={"city": "Washington DC", "state": "District of Columbia", "country": "USA"},
        target_type="individual"
    )
    
    score = service.quick_relevance_check(prospect, understanding)
    
    assert score > 0.3


if __name__ == "__main__":
    pytest.main([__file__, "-v"])