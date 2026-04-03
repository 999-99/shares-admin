from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.product import Product
from app.models.holding import Holding
from app.models.customer import Customer
from app.models.user import User
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate

router = APIRouter()


@router.get("")
async def list_products(
    type: str | None = Query(None),
    status: str | None = Query(None),
    keyword: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    _user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Product)

    if type:
        query = query.where(Product.type == type)
    if status:
        query = query.where(Product.status == status)
    if keyword:
        query = query.where(Product.name.ilike(f"%{keyword}%") | Product.code.ilike(f"%{keyword}%"))

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    query = query.order_by(Product.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    products = result.scalars().all()

    return {
        "items": [ProductResponse.model_validate(p) for p in products],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{product_id}")
async def get_product(product_id: str, _user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return ProductResponse.model_validate(product)


@router.get("/{product_id}/holders")
async def get_product_holders(product_id: str, _user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Holding, Customer)
        .join(Customer, Holding.customer_id == Customer.id)
        .where(Holding.product_id == product_id)
        .order_by(Holding.amount.desc())
    )
    rows = result.all()
    return [
        {
            "id": h.id,
            "customer_id": h.customer_id,
            "product_id": h.product_id,
            "shares": float(h.shares) if h.shares else None,
            "amount": float(h.amount) if h.amount else None,
            "purchase_date": h.purchase_date.isoformat() if h.purchase_date else None,
            "status": h.status,
            "customer_name": c.name,
            "customer_company": c.company,
        }
        for h, c in rows
    ]


@router.post("", status_code=201)
async def create_product(body: ProductCreate, _user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    product = Product(**body.model_dump())
    db.add(product)
    await db.commit()
    await db.refresh(product)
    return ProductResponse.model_validate(product)


@router.put("/{product_id}")
async def update_product(product_id: str, body: ProductUpdate, _user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    update_data = body.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(product, key, value)

    await db.commit()
    await db.refresh(product)
    return ProductResponse.model_validate(product)
