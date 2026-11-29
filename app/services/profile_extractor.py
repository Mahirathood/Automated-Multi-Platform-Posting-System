import logging
import re
import hashlib
from typing import List, Optional
from bs4 import BeautifulSoup
import httpx
from app.schemas import SearchResult, ExtractedProfile

logger = logging.getLogger(__name__)


class ProfileExtractor:
    def __init__(self):
        self._client: Optional[httpx.AsyncClient] = None
        self.email_platform = None
        self._limits = httpx.Limits(max_connections=10, max_keepalive_connections=5)

    @property
    def client(self) -> httpx.AsyncClient:
        if self._client is None or self._client.is_closed:
            self._client = httpx.AsyncClient(
                timeout=15.0,
                follow_redirects=False,
                limits=self._limits,
            )
        return self._client

    async def extract_profiles(self, search_results: List[SearchResult], platform: str) -> List[ExtractedProfile]:
        profiles = []
        
        for result in search_results:
            try:
                profile = await self._extract_single_profile(result, platform)
                if profile:
                    profiles.append(profile)
            except Exception as e:
                logger.error(f"Failed to extract profile from {result.url}: {e}")
        
        return profiles

    async def _extract_single_profile(self, result: SearchResult, platform: str) -> Optional[ExtractedProfile]:
        name = self._extract_name_from_title(result.title, platform)
        
        if not name or len(name) < 2:
            return None
        
        bio = result.snippet or ""
        location = self._extract_location(bio, result.raw_data)
        
        email = None
        phone = None
        whatsapp = None
        
        if platform == "Email":
            email = self._extract_email_from_snippet(result.snippet or "")
            phone = self._extract_phone_from_snippet(result.snippet or "")
        elif platform == "WhatsApp":
            whatsapp = self._extract_whatsapp_from_url(result.url)
        
        try:
            page_content = await self._fetch_page_content(result.url)
            if page_content:
                if not email:
                    email = self._extract_email_from_snippet(page_content)
                if not phone:
                    phone = self._extract_phone_from_snippet(page_content)
                if not whatsapp:
                    whatsapp = self._extract_whatsapp_from_content(page_content)
                if not bio or len(bio) < 50:
                    bio = self._extract_bio_from_page(page_content, platform)
        except Exception as e:
            logger.debug(f"Could not fetch page content for {result.url}: {e}")
        
        confidence = self._calculate_confidence(name, platform, result.url, bio, email, phone, whatsapp)
        
        return ExtractedProfile(
            name=name,
            platform=platform,
            profile_url=result.url,
            location=location,
            bio=bio[:500] if bio else None,
            email=email,
            phone=phone,
            whatsapp=whatsapp,
            confidence=confidence,
            raw_data=result.raw_data
        )

    def _extract_name_from_title(self, title: str, platform: str) -> Optional[str]:
        if not title:
            return None
        
        title = title.strip()
        
        if platform == "LinkedIn":
            name = re.sub(r'\s*[|\-].*$', '', title)
            name = re.sub(r'\s*\(.*?\)\s*', '', name)
            return name.strip() if name else None
        
        elif platform == "X":
            match = re.search(r'@(\w+):', title)
            if match:
                return f"@{match.group(1)}"
            match = re.search(r'^([^:]+):', title)
            if match:
                return match.group(1).strip()
        
        elif platform == "YouTube":
            name = re.sub(r'\s*[|\-].*$', '', title)
            return name.strip() if name else None
        
        elif platform == "Instagram":
            match = re.search(r'(@\w+)', title)
            if match:
                return match.group(1)
            name = re.sub(r'\s*[|\-].*$', '', title)
            return name.strip() if name else None
        
        elif platform in ["Facebook", "Threads"]:
            name = re.sub(r'\s*[|\-].*$', '', title)
            return name.strip() if name else None
        
        return title[:100] if title else None

    def _extract_location(self, bio: str, raw_data: dict) -> Optional[str]:
        if not bio:
            return None
        
        location_patterns = [
            r'(?:based in|located in|from|in)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s*,\s*[A-Z]{2})?)',
            r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*),\s*[A-Z]{2}',
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, bio, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        
        return None

    def _extract_email_from_snippet(self, text: str) -> Optional[str]:
        if not text:
            return None
        emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
        return emails[0] if emails else None

    def _extract_phone_from_snippet(self, text: str) -> Optional[str]:
        if not text:
            return None
        phones = re.findall(r'(?:\+?\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        return phones[0] if phones else None

    def _extract_whatsapp_from_url(self, url: str) -> Optional[str]:
        match = re.search(r'(?:https?://)?(?:wa\.me|whatsapp\.com)/([^\s\)\"\'>]+)', url, re.IGNORECASE)
        if match:
            return f"https://wa.me/{match.group(1)}"
        return None

    def _extract_whatsapp_from_content(self, content: str) -> Optional[str]:
        matches = re.findall(r'(?:https?://)?(?:wa\.me|whatsapp\.com)/([^\s\)\"\'>]+)', content, re.IGNORECASE)
        if matches:
            return f"https://wa.me/{matches[0]}"
        return None

    async def _fetch_page_content(self, url: str) -> Optional[str]:
        if not self._is_safe_url(url):
            logger.debug("Skipping unsafe URL")
            return None
        
        try:
            response = await self.client.get(url, headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            })
            
            if response.is_redirect:
                redirect_url = response.headers.get("Location")
                if redirect_url and not self._is_safe_url(redirect_url):
                    logger.debug("Redirect to unsafe URL blocked")
                    return None
            
            if response.status_code == 200:
                return response.text[:10000]
        except (httpx.RequestError, httpx.HTTPStatusError) as e:
            logger.debug("Failed to fetch page content")
        return None

    def _is_safe_url(self, url: str) -> bool:
        try:
            parsed = httpx.URL(url)
            if parsed.scheme not in ("http", "https"):
                return False
            
            if parsed.port and parsed.port not in (80, 443, 8080, 8443):
                return False
            
            host = parsed.host
            if not host:
                return False
            
            import ipaddress
            try:
                ip = ipaddress.ip_address(host)
                if (ip.is_private or ip.is_loopback or ip.is_link_local 
                    or ip.is_reserved or ip.is_multicast):
                    return False
            except ValueError:
                pass
            
            blocked_hosts = {"localhost", "127.0.0.1", "0.0.0.0", "::1", "localhost.localdomain"}
            if host.lower() in blocked_hosts:
                return False
            
            return True
        except Exception:
            return False

    def _extract_bio_from_page(self, html: str, platform: str) -> Optional[str]:
        try:
            soup = BeautifulSoup(html, 'html.parser')
            
            for script in soup(["script", "style", "noscript"]):
                script.decompose()
            
            text = soup.get_text(separator=' ', strip=True)
            
            if platform == "LinkedIn":
                meta = soup.find("meta", property="og:description")
                if meta:
                    return meta.get("content", "")[:500]
            
            return text[:500]
        except Exception as e:
            logger.debug(f"Failed to extract bio from page: {e}")
            return None

    def _calculate_confidence(self, name: str, platform: str, url: str, bio: str, email: str, phone: str, whatsapp: str) -> float:
        score = 0.3
        
        if name and len(name) > 2:
            score += 0.2
        
        if platform in ["LinkedIn", "X", "YouTube"] and self._is_valid_profile_url(platform, url):
            score += 0.2
        
        if bio and len(bio) > 50:
            score += 0.1
        
        if email:
            score += 0.1
        
        if phone:
            score += 0.05
        
        if whatsapp:
            score += 0.05
        
        return min(score, 1.0)

    def _is_valid_profile_url(self, platform: str, url: str) -> bool:
        patterns = {
            "LinkedIn": r"linkedin\.com/(?:in|pub)/",
            "X": r"(?:twitter|x)\.com/\w+",
            "YouTube": r"youtube\.com/(?:channel/|c/|@)",
            "Instagram": r"instagram\.com/\w+",
            "Facebook": r"facebook\.com/\w+",
            "Threads": r"threads\.net/@\w+",
        }
        
        pattern = patterns.get(platform)
        if pattern:
            return bool(re.search(pattern, url))
        return False

    async def close(self):
        if self._client and not self._client.is_closed:
            await self._client.aclose()
            self._client = None