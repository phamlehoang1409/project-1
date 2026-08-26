from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class CampaignMemberAdd(BaseModel):
    user_id: int
    role: Optional[str] = "MEMBER"

class CampaignMemberOut(BaseModel):
    id: int
    campaign_id: int
    user_id: int
    role: str
    joined_at: Optional[datetime] = None

    class Config:
        from_attributes = True
