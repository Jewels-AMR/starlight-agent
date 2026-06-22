from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
import redis.asyncio as Redis

from src.core.exceptions import BizException
from src.modules.auth.schema import LoginRequest, TokenResponse
from src.modules.captcha.schema import CaptchaVerifyRequest
from src.modules.captcha.service import CaptchaService
from src.modules.user.repository import UserRepository
from src.utils.jwt_utils import encode_jwt
from src.utils.password_utils import verify_password


class AuthService:
    def __init__(self, db: AsyncSession, redis: Redis):
        self.db = db
        self.captcha_service = CaptchaService(redis)
        self.user_repo = UserRepository(db)

    async def login(self, data: LoginRequest) -> TokenResponse:
        """
        登录
        """
        # 校验验证码
        await self.captcha_service.verify_captcha(
            CaptchaVerifyRequest(key=data.captcha_key, code=data.captcha_code)
        )
        # 校验用户是否存在
        user = await self.user_repo.get_by_username(data.username)
        if not user:
            raise BizException(code=400, message="用户不存在")
        # 校验密码
        if not verify_password(data.password, user.hashed_password):
            raise BizException(code=400, message="密码错误")
        # 生成token
        token = encode_jwt({"user_id": user.id, "username": user.username})
        # 修改最后一次登录时间
        user.last_login = datetime.now()
        # 保存用户
        await self.db.commit()
        return TokenResponse(access_token=token)