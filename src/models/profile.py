import msgspec
from typing import Optional, List
from datetime import datetime

class BaseStruct(msgspec.Struct, omit_defaults=True, forbid_unknown_fields=True):
    pass


class Certification(BaseStruct):
    name: str
    issuer: str
    issue_date: Optional[str] = None
    credential_id: Optional[str] = None
    url: Optional[str] = None


class Project(BaseStruct):
    title: str
    description: Optional[str] = None
    duration: Optional[str] = None
    url: Optional[str] = None


class Experience(BaseStruct):
    title: str
    company: str
    duration: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None
    company_url: Optional[str] = None


class Education(BaseStruct):
    school: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    duration: Optional[str] = None


class LinkedInProfile(BaseStruct):
    full_name: str
    profile_url: str
    avatar_url: Optional[str] = None
    location: Optional[str] = None
    profile_image: Optional[str] = None
    about: Optional[str] = None

    experiences: List[Experience] = []
    education: List[Education] = []
    certifications: List[Certification] = []
    projects: List[Project] = []
    skills: List[str] = []

    scraped_at: str = msgspec.field(default_factory=lambda: datetime.now().isoformat())