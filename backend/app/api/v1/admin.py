from typing import Annotated

from fastapi import APIRouter, Depends

from app.api.deps import require_roles
from app.db.models.user import User, UserRole

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/ping", summary="Admin-only health check")
async def admin_ping(
    _: Annotated[User, Depends(require_roles(UserRole.admin))],
) -> dict[str, str]:
    return {"status": "admin-ok"}
