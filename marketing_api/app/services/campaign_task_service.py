from typing import List, Optional
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.campaign import CampaignMember
from app.models.campaign_task import CampaignTask
from app.schemas.campaign_task import TaskCreate, TaskUpdate
from app.core.exceptions import (
    raise_not_found,
    raise_forbidden,
    raise_bad_request
)


# =========================
# CHECK MEMBER
# =========================
def is_member(db: Session, campaign_id: int, user_id: int) -> bool:
    return db.query(CampaignMember).filter(
        CampaignMember.campaign_id == campaign_id,
        CampaignMember.user_id == user_id
    ).first() is not None


# =========================
# SAFE CHECK USER
# =========================
def ensure_user(user: User):
    if not user:
        raise_forbidden("Not authenticated")


# =========================
# CREATE TASK
# =========================
def create_task(db: Session, campaign_id: int, user: User, data: TaskCreate) -> CampaignTask:
    ensure_user(user)

    if user.role != "ADMIN" and not is_member(db, campaign_id, user.id):
        raise_forbidden("Bạn không thuộc chiến dịch này")

    if data.assignee_id:
        if not is_member(db, campaign_id, data.assignee_id):
            raise_bad_request("Người được giao phải là thành viên trong chiến dịch")

    task = CampaignTask(
        campaign_id=campaign_id,
        title=data.title,
        description=data.description,
        assignee_id=data.assignee_id,
        status=data.status or "TODO",
        priority=data.priority or "MEDIUM",
        due_date=data.due_date,
    )

    db.add(task)
    db.commit()
    db.refresh(task)
    return task


# =========================
# LIST TASKS
# =========================
def list_tasks(
    db: Session,
    campaign_id: int,
    user: User,
    status_filter: Optional[str] = None,
    priority_filter: Optional[str] = None,
    assignee_id: Optional[int] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20
) -> List[CampaignTask]:

    ensure_user(user)

    if user.role != "ADMIN" and not is_member(db, campaign_id, user.id):
        raise_forbidden("Bạn không thuộc chiến dịch này")

    query = db.query(CampaignTask).filter(
        CampaignTask.campaign_id == campaign_id
    )

    if status_filter:
        query = query.filter(CampaignTask.status == status_filter)

    if priority_filter:
        query = query.filter(CampaignTask.priority == priority_filter)

    if assignee_id:
        query = query.filter(CampaignTask.assignee_id == assignee_id)

    if search:
        query = query.filter(CampaignTask.title.contains(search))

    return query.order_by(CampaignTask.created_at.desc()).offset(skip).limit(limit).all()


# =========================
# GET TASK
# =========================
def get_task(db: Session, task_id: int, user: User) -> CampaignTask:

    ensure_user(user)

    task = db.query(CampaignTask).filter(
        CampaignTask.id == task_id
    ).first()

    if not task:
        raise_not_found("Không tìm thấy công việc")

    if user.role != "ADMIN" and not is_member(db, task.campaign_id, user.id):
        raise_forbidden("Không có quyền xem công việc này")

    return task


# =========================
# UPDATE TASK
# =========================
def update_task(db: Session, task_id: int, user: User, data: TaskUpdate) -> CampaignTask:

    ensure_user(user)

    task = db.query(CampaignTask).filter(
        CampaignTask.id == task_id
    ).first()

    if not task:
        raise_not_found("Không tìm thấy công việc")

    if user.role != "ADMIN" and not is_member(db, task.campaign_id, user.id):
        raise_forbidden("Không có quyền cập nhật")

    if data.assignee_id is not None:
        if not is_member(db, task.campaign_id, data.assignee_id):
            raise_bad_request("Người được giao không thuộc chiến dịch")
        task.assignee_id = data.assignee_id

    if data.title is not None:
        task.title = data.title

    if data.description is not None:
        task.description = data.description

    if data.status is not None:
        task.status = data.status

    if data.priority is not None:
        task.priority = data.priority

    if data.due_date is not None:
        task.due_date = data.due_date

    db.commit()
    db.refresh(task)
    return task


# =========================
# DELETE TASK
# =========================
def delete_task(db: Session, task_id: int, user: User) -> None:

    ensure_user(user)

    task = db.query(CampaignTask).filter(
        CampaignTask.id == task_id
    ).first()

    if not task:
        raise_not_found("Không tìm thấy công việc")

    if user.role != "ADMIN" and not is_member(db, task.campaign_id, user.id):
        raise_forbidden("Không có quyền xóa công việc")

    db.delete(task)
    db.commit()