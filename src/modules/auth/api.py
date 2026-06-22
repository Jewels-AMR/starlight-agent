from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends
import redis.asyncio as Redis

from src.core.base_schema import ResponseSchema
from src.infra.database import get_db
from src.infra.redis_cathe import get_redis_client
from src.modules.auth.schema import LoginRequest, TokenResponse
from src.modules.auth.service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


#依赖注入
def get_auth_service(
    db: AsyncSession = Depends(get_db),
    redis: Redis = Depends(get_redis_client),
) -> AuthService:
    return AuthService(db, redis)


"""
登录路由
"""
#POST /api/v1/auth/login
@router.post("/login", response_model=ResponseSchema[TokenResponse], summary="登录")
async def login(
    data: LoginRequest,
    svc: AuthService = Depends(get_auth_service),
):
    token = await svc.login(data)
    return ResponseSchema(data=token)
