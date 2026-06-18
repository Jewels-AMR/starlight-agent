from fastapi import FastAPI
from src.core.config import get_settings
from src.core.exceptions import register_exception_handlers
from src.middlewares.logging import LoggingMiddleware
#from src.routes import router
from src.core.logger import setup_logger
from contextlib import asynccontextmanager
from src.modules.user.api import router as user_router

#使用上下文管理器感知项目的生命周期
app = FastAPI()


@asynccontextmanager
async def lifespan(app: FastAPI):
        setup_logger()
        # 应用启动时执行
        logger.info("应用启动")
        # 应用关闭时执行
        logger.info("应用关闭")
        yield
        # 关闭数据库连接
        await close_db_connection()
        # 关闭日志记录器
        logger.remove()
        logger.info("日志记录器已关闭")

def create_app() -> FastAPI:
    settings = get_settings()
    # 从配置中获取应用名称和版本，创建fastapi应用
    app = FastAPI(title=settings.APP_NAME, version=settings.APP_VERSION)
    # 注册中间件
    app.add_middleware(LoggingMiddleware)
    # 注册异常处理器
    register_exception_handlers(app)
     # 注册路由
    app.include_router(user_router)
    return app


@app.get("/health")
async def root():
    return {"message": "Hello World"}