import logging
import re
import hashlib
from typing import List, Dict, Optional
from collections import defaultdict
from rapidfuzz import fuzz
from app.schemas import ExtractedProfile, Prospect, SocialLink

logger = logging.getLogger(__name__)


class DeduplicationService:
    def __init__(self, name_threshold: float = 85.0, contact_threshold: float = 95.0):
        self.name_threshold = name_threshold
        self.contact_threshold = contact_threshold

    def deduplicate(self, profiles: List[ExtractedProfile]) -> List[Prospect]:
        if not profiles:
            return []
        
        logger.info(f"Deduplicating {len(profiles)} profiles")
        
        groups = self._group_by_exact_contact(profiles)
        logger.info(f"After exact contact grouping: {len(groups)} groups")
        
        merged_groups = self._merge_by_name_similarity(groups)
        logger.info(f"After name similarity merging: {len(merged_groups)} groups")
        
        prospects = self._create_prospects(merged_groups)
        logger.info(f"Created {len(prospects)} prospects")
        
        return prospects

    def _get_profile_hash(self, profile: ExtractedProfile) -> str:
        data = f"{profile.name}|{profile.platform}|{profile.profile_url}"
        return hashlib.md5(data.encode()).hexdigest()[:16]

    def _group_by_exact_contact(self, profiles: List[ExtractedProfile]) -> Dict[str, List[ExtractedProfile]]:
        contact_groups = defaultdict(list)
        no_contact_profiles = []
        
        for profile in profiles:
            contact_key = self._get_contact_key(profile)
            if contact_key:
                contact_groups[contact_key].append(profile)
            else:
                no_contact_profiles.append(profile)
        
        for profile in no_contact_profiles:
            contact_groups[f"no_contact_{self._get_profile_hash(profile)}"] = [profile]
        
        return dict(contact_groups)

    def _get_contact_key(self, profile: ExtractedProfile) -> Optional[str]:
        if profile.email:
            return f"email:{profile.email.lower()}"
        if profile.phone:
            return f"phone:{re.sub(r'\D', '', profile.phone)}"
        if profile.whatsapp:
            return f"whatsapp:{profile.whatsapp}"
        return None

    def _merge_by_name_similarity(self, groups: Dict[str, List[ExtractedProfile]]) -> List[List[ExtractedProfile]]:
        group_list = list(groups.values())
        merged = []
        used = set()
        
        for i, group1 in enumerate(group_list):
            if i in used:
                continue
            
            current_group = list(group1)
            used.add(i)
            
            for j, group2 in enumerate(group_list):
                if j in used or i == j:
                    continue
                
                if self._groups_similar(group1, group2):
                    current_group.extend(group2)
                    used.add(j)
            
            merged.append(current_group)
        
        return merged

    def _groups_similar(self, group1: List[ExtractedProfile], group2: List[ExtractedProfile]) -> bool:
        for p1 in group1:
            for p2 in group2:
                if self._profiles_similar(p1, p2):
                    return True
        return False

    def _profiles_similar(self, p1: ExtractedProfile, p2: ExtractedProfile) -> bool:
        if p1.platform == p2.platform and p1.profile_url == p2.profile_url:
            return True
        
        name_similarity = fuzz.ratio(p1.name.lower(), p2.name.lower())
        if name_similarity >= self.name_threshold:
            if p1.location and p2.location:
                loc_similarity = fuzz.ratio(p1.location.lower(), p2.location.lower())
                if loc_similarity >= 80:
                    return True
            if not p1.location and not p2.location:
                return True
        
        return False

    def _create_prospects(self, groups: List[List[ExtractedProfile]]) -> List[Prospect]:
        prospects = []
        
        for group in groups:
            if not group:
                continue
            
            best_profile = max(group, key=lambda p: p.confidence)
            
            name = best_profile.name
            location = best_profile.location
            
            social_links = []
            seen_urls = set()
            
            for profile in group:
                if profile.profile_url not in seen_urls:
                    social_links.append(SocialLink(
                        platform=profile.platform,
                        link=profile.profile_url
                    ))
                    seen_urls.add(profile.profile_url)
                
                if profile.email:
                    email_link = f"mailto:{profile.email}"
                    if email_link not in seen_urls:
                        social_links.append(SocialLink(platform="Email", link=email_link))
                        seen_urls.add(email_link)
                
                
                
                if profile.whatsapp:
                    if profile.whatsapp not in seen_urls:
                        social_links.append(SocialLink(platform="WhatsApp", link=profile.whatsapp))
                        seen_urls.add(profile.whatsapp)
            
            prospect = Prospect(
                name=name,
                location=location,
                social_link=social_links
            )
            prospects.append(prospect)
        
        return prospects