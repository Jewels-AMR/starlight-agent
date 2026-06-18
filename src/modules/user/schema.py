from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str


class UserRead(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool

# 配置模型从数据库字段映射，可以直接从orm模型读取数据
    model_config = {"from_attributes": True}