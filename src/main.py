from contextlib import asynccontextmanager

from fastapi import FastAPI
from loguru import logger

from src.core.config import get_settings
from src.core.exceptions import register_exception_handlers
from src.core.logger import setup_logger
from src.infra.database import engine
from src.middlewares.logging import LoggingMiddleware
from src.modules.captcha.api import router as captcha_router
from src.modules.user.api import router as user_router
from src.modules.auth.api import router as auth_router
from src.modules.permission.api import router as permission_router
from src.modules.role.api import router as role_router



@asynccontextmanager
async def lifespan(_app: FastAPI):
    setup_logger()
    logger.info("应用启动") 
    yield
    logger.info("应用关闭")
    await engine.dispose()

def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        lifespan=lifespan,
    )
    app.add_middleware(LoggingMiddleware)
    register_exception_handlers(app)
    app.include_router(user_router, prefix="/api/v1")
    app.include_router(captcha_router, prefix="/api/v1")
    app.include_router(auth_router, prefix="/api/v1")
    app.include_router(permission_router, prefix="/api/v1")
    app.include_router(role_router, prefix="/api/v1")
    
    return app


app = create_app()


@app.get("/health")
async def root():
    return {"message": "Hello World"}
