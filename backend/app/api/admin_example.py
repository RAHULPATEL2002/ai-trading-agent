from fastapi import APIRouter, Depends

from app.auth.dependencies import require_roles
from app.auth.permissions import ROLE_ADMIN
from app.schemas.auth import UserOut

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/ping", response_model=UserOut)
async def admin_ping(current_user=Depends(require_roles(ROLE_ADMIN))):
    return current_user
