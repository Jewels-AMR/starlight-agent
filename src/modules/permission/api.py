# POST	/api/v1/permissions	创建权限
# GET	/api/v1/permissions	权限列表
# GET	/api/v1/permissions/{permission_id}	权限详情
# PUT	/api/v1/permissions/{permission_id}	更新权限
# DELETE	/api/v1/permissions/{permission_id}	删除权限

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.base_schema import ResponseSchema
from src.infra.database import get_db
from src.modules.permission.schema import PermissionCreate, PermissionUpdate, PermissionRead
from src.modules.permission.service import PermissionService

router = APIRouter(prefix="/permissions", tags=["权限"])

def get_permission_service(db: AsyncSession = Depends(get_db)):
    """获取 PermissionService 实例"""
    return PermissionService(db)

@router.get("/{permission_id}", response_model=ResponseSchema[PermissionRead], summary="获取权限详情")
async def get_permission(
    permission_id: int,
    svc: PermissionService = Depends(get_permission_service),
) -> PermissionRead:
    """获取权限详情"""
    permission = await svc.get_permission(permission_id)
    if not permission:
        raise BizException(code=404, message="权限不存在")
    data = PermissionRead.model_validate(permission)
    return ResponseSchema(data=data)

@router.get("/", response_model=ResponseSchema[list[PermissionRead]], summary="获取权限列表")
async def get_permissions(
    svc: PermissionService = Depends(get_permission_service),
) -> list[PermissionRead]:
    """获取权限列表"""
    permissions = await svc.list_permissions()
    data = [PermissionRead.model_validate(permission) for permission in permissions]
    return ResponseSchema(data=data)

@router.post("/", response_model=ResponseSchema[PermissionRead], summary="创建权限")
async def create_permission(
    data: PermissionCreate,
    svc: PermissionService = Depends(get_permission_service),
) -> PermissionRead:
    """创建权限"""
    permission = await svc.create_permission(data)
    data = PermissionRead.model_validate(permission)
    return ResponseSchema(data=data)

@router.put("/{permission_id}", response_model=ResponseSchema[PermissionRead], summary="更新权限")
async def update_permission(
    permission_id: int,
    data: PermissionUpdate,
    svc: PermissionService = Depends(get_permission_service),
) -> PermissionRead:
    """更新权限"""
    permission = await svc.update_permission(permission_id, data)
    data = PermissionRead.model_validate(permission)
    return ResponseSchema(data=data)


@router.delete("/{permission_id}", summary="删除权限")
async def delete_permission(
    permission_id: int,
    svc: PermissionService = Depends(get_permission_service),
) -> None:
    """删除权限"""
    await svc.delete_permission(permission_id)
    return ResponseSchema(data=None)
        