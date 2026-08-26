from typing import List, Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.schemas.campaign_task import TaskCreate, TaskUpdate, TaskOut
from app.dependencies.auth import get_current_user
from app.services.campaign_task_service import (
    create_task,
    list_tasks,
    get_task,
    update_task,
    delete_task
)

router = APIRouter(tags=["Campaign Tasks"])

@router.post("/campaigns/{campaign_id}/campaign-tasks", response_model=TaskOut, status_code=status.HTTP_201_CREATED, summary="Tạo đầu việc")
def create_new_task(campaign_id: int, data: TaskCreate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return create_task(db, campaign_id, current_user.id, data)

@router.get("/campaigns/{campaign_id}/campaign-tasks", response_model=List[TaskOut], summary="Danh sách task theo chiến dịch")
def list_all_tasks(
    campaign_id: int,
    status_filter: Optional[str] = Query(None, alias="status"),
    priority_filter: Optional[str] = Query(None, alias="priority"),
    assignee_id: Optional[int] = None,
    search: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user = Depends(get_current_user)
):
    return list_tasks(db, campaign_id, current_user.id, status_filter, priority_filter, assignee_id, search, skip, limit)

@router.get("/campaign-tasks/{task_id}", response_model=TaskOut, summary="Xem chi tiết đầu việc")
def get_task_detail(task_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return get_task(db, task_id, current_user.id)

@router.patch("/campaign-tasks/{task_id}", response_model=TaskOut, summary="Cập nhật đầu việc")
def update_task_detail(task_id: int, data: TaskUpdate, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    return update_task(db, task_id, current_user.id, data)

@router.delete("/campaign-tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Xóa đầu việc")
def delete_task_detail(task_id: int, db: Session = Depends(get_db), current_user = Depends(get_current_user)):
    delete_task(db, task_id, current_user.id)
    return None
