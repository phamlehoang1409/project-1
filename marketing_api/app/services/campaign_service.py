from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.campaign import Campaign, CampaignMember
from app.models.user import User
from app.schemas.campaign import CampaignCreate, CampaignUpdate
from app.schemas.campaign_member import CampaignMemberAdd
from app.core.exceptions import raise_not_found, raise_forbidden, raise_bad_request

def create_campaign(db: Session, data: CampaignCreate, owner_id: int) -> Campaign:
    campaign = Campaign(
        name=data.name,
        description=data.description,
        budget=data.budget if data.budget is not None else 0.0,
        status=data.status if data.status else "PLANNING",
        start_date=data.start_date,
        end_date=data.end_date,
        is_deleted=False,
        owner_id=owner_id
    )
    db.add(campaign)
    db.commit()
    db.refresh(campaign)
    return campaign

def get_campaigns(db: Session, current_user: User) -> List[Campaign]:
    query = db.query(Campaign).filter(Campaign.is_deleted == False)
    if current_user.role != "ADMIN":
        query = query.filter(Campaign.owner_id == current_user.id)
    return query.all()

def get_campaign_by_id(db: Session, campaign_id: int, current_user: User) -> Campaign:
    query = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.is_deleted == False)
    if current_user.role != "ADMIN":
        query = query.filter(Campaign.owner_id == current_user.id)
    campaign = query.first()
    if not campaign:
        raise raise_not_found("Chiến dịch không tồn tại hoặc bạn không có quyền truy cập")
    return campaign

def update_campaign(db: Session, campaign_id: int, data: CampaignUpdate, current_user: User) -> Campaign:
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.is_deleted == False).first()
    if not campaign:
        raise raise_not_found("Chiến dịch không tồn tại")
    if current_user.role != "ADMIN" and campaign.owner_id != current_user.id:
        raise raise_forbidden("Bạn không có quyền chỉnh sửa chiến dịch này")
    
    update_data = data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(campaign, field, value)
        
    db.commit()
    db.refresh(campaign)
    return campaign

def delete_campaign(db: Session, campaign_id: int, current_user: User) -> None:
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.is_deleted == False).first()
    if not campaign:
        raise raise_not_found("Chiến dịch không tồn tại")
    if current_user.role != "ADMIN" and campaign.owner_id != current_user.id:
        raise raise_forbidden("Bạn không có quyền xóa chiến dịch này")
    
    campaign.is_deleted = True
    db.commit()

def add_member_to_campaign(db: Session, campaign_id: int, data: CampaignMemberAdd, current_user: User) -> CampaignMember:
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.is_deleted == False).first()
    if not campaign:
        raise raise_not_found("Chiến dịch không tồn tại")
    if current_user.role != "ADMIN" and campaign.owner_id != current_user.id:
        raise raise_forbidden("Chỉ Admin hoặc Owner mới có quyền thêm thành viên")
    
    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise raise_not_found("Người dùng cần thêm không tồn tại")
        
    existing_member = db.query(CampaignMember).filter(
        CampaignMember.campaign_id == campaign_id,
        CampaignMember.user_id == data.user_id
    ).first()
    if existing_member:
        raise raise_bad_request("Người dùng này đã là thành viên của chiến dịch")
        
    member = CampaignMember(
        campaign_id=campaign_id,
        user_id=data.user_id,
        role=data.role if data.role else "MEMBER"
    )
    db.add(member)
    db.commit()
    db.refresh(member)
    return member

def get_campaign_members(db: Session, campaign_id: int, current_user: User) -> List[CampaignMember]:
    campaign = db.query(Campaign).filter(Campaign.id == campaign_id, Campaign.is_deleted == False).first()
    if not campaign:
        raise raise_not_found("Chiến dịch không tồn tại")
    if current_user.role != "ADMIN" and campaign.owner_id != current_user.id:
        raise raise_forbidden("Bạn không có quyền xem thành viên của chiến dịch này")
    return db.query(CampaignMember).filter(CampaignMember.campaign_id == campaign_id).all()
