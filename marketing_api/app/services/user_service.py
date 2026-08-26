from typing import List, Optional
from sqlalchemy import or_
from sqlalchemy.orm import Session
from app.models.user import User

def get_users(db: Session, search: Optional[str] = None) -> List[User]:
    query = db.query(User)
    if search:
        search_pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                User.email.ilike(search_pattern),
                User.full_name.ilike(search_pattern)
            )
        )
    return query.all()
