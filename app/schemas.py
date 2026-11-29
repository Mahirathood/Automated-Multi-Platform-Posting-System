import re

from pydantic import BaseModel, Field, HttpUrl, field_validator


class PostRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=200, description="Message to post (max 200 characters)")

    @field_validator("message")
    @classmethod
    def validate_message(cls, v: str) -> str:
        urls = re.findall(r'https?://[^\s]+', v)
        if len(urls) != 1:
            raise ValueError("Message must contain exactly one CTA link (URL)")
        url = urls[0]
        if not re.match(r'^https?://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s]*)?$', url):
            raise ValueError("Invalid URL format")
        return v


class PlatformResult(BaseModel):
    platform: str
    status: str = Field(..., pattern="^(success|failed)$")
    posted_url: HttpUrl | None = None
    public_access: bool = False
    date: str | None = None
    time: str | None = None
    error: str | None = None


class PostResponse(BaseModel):
    success: bool
    results: list[PlatformResult]


class SocialLink(BaseModel):
    platform: str
    link: str


class Prospect(BaseModel):
    name: str
    location: str | None = None
    social_link: list[SocialLink] = Field(default_factory=list)


class ProspectDiscoveryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500, description="Natural language prospect discovery query")


class ProspectDiscoveryResponse(BaseModel):
    success: bool
    query: str
    total_prospects: int
    prospects: list[Prospect]


class QueryUnderstanding(BaseModel):
    interest: str
    audience: str
    location: dict
    target_type: str = "individual"


class SearchResult(BaseModel):
    platform: str
    title: str
    url: str
    snippet: str | None = None
    raw_data: dict | None = None


class ExtractedProfile(BaseModel):
    name: str
    platform: str
    profile_url: str
    location: str | None = None
    bio: str | None = None
    email: str | None = None
    phone: str | None = None
    whatsapp: str | None = None
    confidence: float = 0.0
    raw_data: dict | None = None