from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.campaign import CampaignCreate, CampaignUpdate, CampaignOut
from app.schemas.campaign_member import CampaignMemberAdd, CampaignMemberOut
from app.models.user import User
from app.dependencies.auth import get_current_user
from app.services.campaign_service import (
    create_campaign,
    get_campaigns,
    get_campaign_by_id,
    update_campaign,
    delete_campaign,
    add_member_to_campaign,
    get_campaign_members
)

router = APIRouter(prefix="/campaigns", tags=["Campaigns"])

@router.post("", response_model=CampaignOut, status_code=status.HTTP_201_CREATED, summary="Tạo chiến dịch mới")
def create_new_campaign(
    data: CampaignCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return create_campaign(db, data, owner_id=current_user.id)

@router.get("", response_model=List[CampaignOut], summary="Danh sách chiến dịch")
def list_campaigns(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_campaigns(db, current_user=current_user)

@router.get("/{campaign_id}", response_model=CampaignOut, summary="Chi tiết chiến dịch")
def get_campaign_detail(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_campaign_by_id(db, campaign_id, current_user=current_user)

@router.patch("/{campaign_id}", response_model=CampaignOut, summary="Cập nhật từng phần chiến dịch")
def patch_campaign(
    campaign_id: int,
    data: CampaignUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return update_campaign(db, campaign_id, data, current_user)

@router.delete("/{campaign_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Xóa mềm chiến dịch")
def remove_campaign(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    delete_campaign(db, campaign_id, current_user)

@router.post("/{campaign_id}/members", response_model=CampaignMemberOut, status_code=status.HTTP_201_CREATED, summary="Thêm thành viên vào chiến dịch")
def add_member(
    campaign_id: int,
    data: CampaignMemberAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return add_member_to_campaign(db, campaign_id, data, current_user)

@router.get("/{campaign_id}/members", response_model=List[CampaignMemberOut], summary="Danh sách thành viên của chiến dịch")
def list_campaign_members(
    campaign_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return get_campaign_members(db, campaign_id, current_user=current_user)
