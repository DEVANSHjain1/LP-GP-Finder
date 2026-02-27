from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Contact:
    name: str
    role: str
    linkedin_url: Optional[str] = None
    email: Optional[str] = None

@dataclass
class Company:
    name: str
    domain: str
    description: str
    stage: str
    status: str
    contacts: List[Contact]
