from fastapi import APIRouter

from app.api.v1.endpoints import (
    admin,
    auth,
    chatbot,
    donations,
    donors,
    hospitals,
    matching,
    notifications,
    requests,
    users,
)

router = APIRouter()
for module in (auth, users, donors, hospitals, requests, matching, donations, notifications, chatbot, admin):
    router.include_router(module.router)
