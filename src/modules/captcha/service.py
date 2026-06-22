import redis.asyncio as Redis
import random
import string
import uuid
import base64
from captcha.image import ImageCaptcha
from src.core.exceptions import BizException
from src.modules.captcha.schema import CaptchaRead, CaptchaVerifyRequest



class CaptchaService:
    """
    验证码服务
    """
    #过期时间
    EXPIRE_TIME = 60 * 5
    #验证码前缀
    CAPTCHA_PREFIX = "captcha:"

    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    def random_code(self) -> str:
        """
        生成验证码
        """
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        #去除可能混淆的字符
        code = code.replace('O', '0').replace('I', '1').replace('l', '1')
        return code 

    async def create_captcha(self) -> CaptchaRead:
        """
        创建验证码
        """
        #1.得到随机验证码
        code = self.random_code()

        #2.验证码唯一id
        captcha_id = str(uuid.uuid4())

        #3.验证码键值
        key = self.CAPTCHA_PREFIX + captcha_id
        # 保存验证码到Redis
        await self.redis.set(key, code , ex = self.EXPIRE_TIME)

        #========以上服务端保存验证码到Redis，返回验证码id和验证码字符串
        #========以下服务端返回验证码id和验证码图片编码base64给前端
         # 生成图片
        image_captcha = ImageCaptcha(width=162, height=54)
        image_data = image_captcha.generate(code)
        b64 = base64.b64encode(image_data.read()).decode()
        return CaptchaRead(
            key=captcha_id,
            image = f"data:image/png;base64,{b64}",
        )
        """
        校验验证码
        """
    async def verify_captcha(self, data: CaptchaVerifyRequest) -> bool:
        redis_key = self.CAPTCHA_PREFIX + data.key
        cached_code = await self.redis.get(redis_key)
        if not cached_code:
            raise BizException(code=400, message="验证码不存在或已过期")

        is_valid = cached_code.upper() == data.code.upper()
        if not is_valid:
            raise BizException(code=400, message="验证码错误")

        await self.redis.delete(redis_key)
        return True
