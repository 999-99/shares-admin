from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.dependencies import require_permission
from app.models.user import User, Role
from app.schemas.auth import UserCreate, UserUpdate, UserResponse, RoleResponse
from app.auth_utils import hash_password

router = APIRouter()


@router.get("/roles", response_model=list[RoleResponse])
async def list_roles(
    _user=Depends(require_permission("users:manage")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Role).order_by(Role.name))
    return [RoleResponse.model_validate(r) for r in result.scalars().all()]


@router.get("")
async def list_users(
    keyword: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _user=Depends(require_permission("users:manage")),
    db: AsyncSession = Depends(get_db),
):
    query = select(User).options(selectinload(User.role))
    if keyword:
        query = query.where(
            User.username.ilike(f"%{keyword}%") | User.display_name.ilike(f"%{keyword}%")
        )

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0
    query = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    users = result.scalars().all()

    return {
        "items": [UserResponse.model_validate(u) for u in users],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.post("", status_code=201, response_model=UserResponse)
async def create_user(
    body: UserCreate,
    _user=Depends(require_permission("users:manage")),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.execute(select(User).where(User.username == body.username))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="用户名已存在")

    new_user = User(
        username=body.username,
        password_hash=hash_password(body.password),
        display_name=body.display_name,
        email=body.email,
        role_id=body.role_id,
        is_active=body.is_active,
    )
    db.add(new_user)
    await db.commit()

    result = await db.execute(
        select(User).options(selectinload(User.role)).where(User.id == new_user.id)
    )
    return UserResponse.model_validate(result.scalar_one())


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: str,
    body: UserUpdate,
    _user=Depends(require_permission("users:manage")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    target = result.scalar_one_or_none()
    if not target:
        raise HTTPException(status_code=404, detail="用户不存在")

    update_data = body.model_dump(exclude_unset=True)
    if "password" in update_data:
        pwd = update_data.pop("password")
        if pwd:
            target.password_hash = hash_password(pwd)
    for key, value in update_data.items():
        setattr(target, key, value)

    await db.commit()
    result = await db.execute(
        select(User).options(selectinload(User.role)).where(User.id == user_id)
    )
    return UserResponse.model_validate(result.scalar_one())


@router.delete("/{user_id}")
async def delete_user(
    user_id: str,
    user=Depends(require_permission("users:manage")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(User).where(User.id == user_id))
    target = result.scalar_one_or_none()
    if not target:
        raise HTTPException(status_code=404, detail="用户不存在")
    if target.id == user.id:
        raise HTTPException(status_code=400, detail="不能删除自己的账户")
    await db.delete(target)
    await db.commit()
    return {"detail": "用户已删除"}
