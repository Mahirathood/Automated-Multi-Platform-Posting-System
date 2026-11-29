import json
import logging
from typing import Optional
from app.config import get_settings
from app.schemas import QueryUnderstanding

logger = logging.getLogger(__name__)

QUERY_UNDERSTANDING_PROMPT = """
You are an expert at understanding natural language prospect discovery queries.
Extract structured search parameters from the user's query.

Query: "{query}"

Return a JSON object with these exact fields:
{{
  "interest": "main topic/interest (e.g., Football, Digital Marketing, Startups, Cricket, Restaurants)",
  "audience": "target audience description (e.g., Football lovers, Digital marketing agency owners, Startup founders, Cricket enthusiasts, Restaurant owners)",
  "location": {{
    "city": "city name or null",
    "state": "state/province name or null",
    "country": "country name or null"
  }},
  "target_type": "individual or business"
}}

Rules:
- Extract city, state, country when mentioned (e.g., "Washington DC in USA" → city: "Washington DC", state: "District of Columbia", country: "USA")
- If only country mentioned, set city and state to null
- If only city mentioned without country, infer country if obvious
- Interest should be the core topic (Football, Digital Marketing, Cricket, etc.)
- Audience should describe WHO we're looking for
- Target type is usually "individual" unless query specifies "companies", "agencies", "businesses"
- Return ONLY valid JSON, no extra text
"""


class LLMService:
    def __init__(self):
        self.settings = get_settings()
        self.provider = self.settings.llm_provider.lower()
        self._init_client()

    def _init_client(self):
        if self.provider == "gemini":
            try:
                import google.generativeai as genai
                if self.settings.gemini_api_key:
                    genai.configure(api_key=self.settings.gemini_api_key)
                    self.client = genai.GenerativeModel(self.settings.llm_model)
                    logger.info(f"Initialized Gemini model: {self.settings.llm_model}")
                else:
                    self.client = None
                    logger.warning("Gemini API key not configured")
            except ImportError:
                self.client = None
                logger.warning("google-generativeai not installed")
        elif self.provider == "openai":
            try:
                from openai import AsyncOpenAI
                if self.settings.openai_api_key:
                    self.client = AsyncOpenAI(api_key=self.settings.openai_api_key)
                    logger.info(f"Initialized OpenAI model: {self.settings.llm_model}")
                else:
                    self.client = None
                    logger.warning("OpenAI API key not configured")
            except ImportError:
                self.client = None
                logger.warning("openai not installed")
        elif self.provider == "anthropic":
            try:
                from anthropic import AsyncAnthropic
                if self.settings.anthropic_api_key:
                    self.client = AsyncAnthropic(api_key=self.settings.anthropic_api_key)
                    logger.info(f"Initialized Anthropic model: {self.settings.llm_model}")
                else:
                    self.client = None
                    logger.warning("Anthropic API key not configured")
            except ImportError:
                self.client = None
                logger.warning("anthropic not installed")
        else:
            self.client = None
            logger.warning(f"Unknown LLM provider: {self.provider}")

    async def understand_query(self, query: str) -> Optional[QueryUnderstanding]:
        if not self.client:
            logger.error("LLM client not initialized")
            return None

        def sanitize(text: str) -> str:
            if not text:
                return ""
            return text.replace("{", "{{").replace("}", "}}").replace("\n", " ").strip()

        prompt = QUERY_UNDERSTANDING_PROMPT.format(query=sanitize(query))

        try:
            if self.provider == "gemini":
                response = await self.client.generate_content_async(prompt)
                text = response.text
            elif self.provider == "openai":
                response = await self.client.chat.completions.create(
                    model=self.settings.llm_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    response_format={"type": "json_object"}
                )
                text = response.choices[0].message.content
            elif self.provider == "anthropic":
                response = await self.client.messages.create(
                    model=self.settings.llm_model,
                    max_tokens=500,
                    temperature=0.1,
                    messages=[{"role": "user", "content": prompt}]
                )
                text = response.content[0].text
            else:
                return None

            logger.debug("LLM raw response received")
            data = json.loads(text)
            return QueryUnderstanding(**data)

        except json.JSONDecodeError as e:
            logger.error("Failed to parse LLM JSON response")
            return None
        except Exception as e:
            logger.error("LLM query understanding failed")
            return None

    async def classify_relevance(self, query: str, profile: dict) -> float:
        if not self.client:
            return 0.5

        def sanitize(text: str) -> str:
            if not text:
                return "N/A"
            return text.replace("{", "{{").replace("}", "}}").replace("\n", " ").strip()[:500]

        prompt = f"""
        Rate the relevance of this profile to the search query on a scale of 0.0 to 1.0.
        
        Query: "{sanitize(query)}"
        
        Profile:
        - Name: {sanitize(profile.get('name', 'Unknown'))}
        - Platform: {sanitize(profile.get('platform', 'Unknown'))}
        - Bio/Description: {sanitize(profile.get('bio', 'N/A'))}
        - Location: {sanitize(profile.get('location', 'N/A'))}
        - URL: {sanitize(profile.get('profile_url', 'N/A'))}
        
        Consider:
        1. Does the profile show interest/expertise in the query topic?
        2. Does the location match?
        3. Is this the right type of person (individual vs business)?
        4. Is the profile authentic and public?
        
        Return ONLY a JSON object: {{"score": 0.0-1.0, "reason": "brief explanation"}}
        """

        try:
            if self.provider == "gemini":
                response = await self.client.generate_content_async(prompt)
                text = response.text
            elif self.provider == "openai":
                response = await self.client.chat.completions.create(
                    model=self.settings.llm_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    response_format={"type": "json_object"}
                )
                text = response.choices[0].message.content
            elif self.provider == "anthropic":
                response = await self.client.messages.create(
                    model=self.settings.llm_model,
                    max_tokens=300,
                    temperature=0.1,
                    messages=[{"role": "user", "content": prompt}]
                )
                text = response.content[0].text
            else:
                return 0.5

            data = json.loads(text)
            return float(data.get("score", 0.5))

        except Exception as e:
            logger.error(f"Relevance classification failed: {e}")
            return 0.5