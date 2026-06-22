from fastapi import APIRouter
from src.core.base_schema import ResponseSchema
from src.infra.redis_cathe import get_redis_client
import redis.asyncio as Redis
from src.modules.captcha.service import CaptchaService
from src.modules.captcha.schema import (
    CaptchaRead,
    CaptchaVerifyRequest,
    CaptchaVerifyResponse,
)

from fastapi import Depends



router = APIRouter(prefix="/captcha", tags=["验证码"])
# 验证码路由

# 验证码服务依赖注入
def get_captcha_service(redis: Redis = Depends(get_redis_client))  -> CaptchaService:
    # 生成验证码
    return CaptchaService(redis=redis)


# 获取验证码接口，GET /api/v1/captcha
@router.get("", response_model=ResponseSchema[CaptchaRead], summary="获取验证码")
async def get_captcha(
    svc: CaptchaService = Depends(get_captcha_service)
):
    # 生成验证码
    captcha = await svc.create_captcha()
    return ResponseSchema(data=captcha) 
    # 保存验证码到Redis


@router.post("/verify", response_model=ResponseSchema[CaptchaVerifyResponse], summary="校验验证码")
async def verify_captcha(
    data: CaptchaVerifyRequest,
    svc: CaptchaService = Depends(get_captcha_service),
):
    verified = await svc.verify_captcha (data) 
    return ResponseSchema(data=CaptchaVerifyResponse(verified=verified))
