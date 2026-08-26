from fastapi import FastAPI

from app.db.database import Base, engine, SessionLocal
from app.routers import auth, users, campaigns, campaign_tasks
from app.services.auth_service import create_default_admin


Base.metadata.create_all(bind=engine)


app = FastAPI(title="Marketing Campaign Management API")


app.include_router(auth.router)
app.include_router(users.router)
app.include_router(campaigns.router)
app.include_router(campaign_tasks.router)


db = SessionLocal()

try:
    create_default_admin(db)
finally:
    db.close()