from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class CampaignCreate(BaseModel):
    name: str
    description: Optional[str] = None
    budget: Optional[float] = 0.0
    status: Optional[str] = "PLANNING"
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    budget: Optional[float] = None
    status: Optional[str] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None

class CampaignOut(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    owner_id: int
    status: Optional[str] = "PLANNING"
    budget: Optional[float] = 0.0
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True
