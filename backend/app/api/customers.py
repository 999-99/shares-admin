from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.customer import Customer
from app.models.holding import Holding
from app.models.product import Product
from app.models.follow_up import FollowUp
from app.models.user import User
from app.schemas.customer import (
    CustomerCreate,
    CustomerResponse,
    FollowUpCreate,
    HoldingCreate,
)

router = APIRouter()


def _apply_sales_filter(query, user: User):
    """Filter customers by sales_person for non-admin users."""
    if user.role and user.role.name != "admin":
        query = query.where(Customer.sales_person == user.display_name)
    return query


@router.get("")
async def list_customers(
    keyword: str | None = Query(None),
    risk_preference: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Customer)
    query = _apply_sales_filter(query, user)

    if keyword:
        query = query.where(
            Customer.name.ilike(f"%{keyword}%")
            | Customer.company.ilike(f"%{keyword}%")
            | Customer.phone.ilike(f"%{keyword}%")
        )
    if risk_preference:
        query = query.where(Customer.risk_preference == risk_preference)

    count_query = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_query)).scalar() or 0

    query = query.order_by(Customer.total_assets.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    customers = result.scalars().all()

    return {
        "items": [CustomerResponse.model_validate(c) for c in customers],
        "total": total,
        "page": page,
        "page_size": page_size,
    }


@router.get("/{customer_id}")
async def get_customer(customer_id: str, user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    query = select(Customer).where(Customer.id == customer_id)
    query = _apply_sales_filter(query, user)
    result = await db.execute(query)
    customer = result.scalar_one_or_none()
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    return CustomerResponse.model_validate(customer)


@router.post("", status_code=201)
async def create_customer(body: CustomerCreate, _user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    customer = Customer(**body.model_dump())
    db.add(customer)
    await db.commit()
    await db.refresh(customer)
    return CustomerResponse.model_validate(customer)


@router.get("/{customer_id}/holdings")
async def get_customer_holdings(customer_id: str, _user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Holding, Product)
        .join(Product, Holding.product_id == Product.id)
        .where(Holding.customer_id == customer_id)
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
            "created_at": h.created_at.isoformat(),
            "updated_at": h.updated_at.isoformat(),
            "product_name": p.name,
            "product_code": p.code,
            "product_type": p.type,
            "product_nav": float(p.nav) if p.nav else None,
        }
        for h, p in rows
    ]


@router.post("/{customer_id}/holdings", status_code=201)
async def add_customer_holding(customer_id: str, body: HoldingCreate, _user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Customer).where(Customer.id == customer_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Customer not found")

    holding = Holding(customer_id=customer_id, **body.model_dump())
    db.add(holding)
    await db.commit()
    await db.refresh(holding)
    return {"id": holding.id, "customer_id": holding.customer_id, "product_id": holding.product_id}


@router.get("/{customer_id}/follow-ups")
async def get_customer_follow_ups(customer_id: str, _user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(FollowUp, Product)
        .outerjoin(Product, FollowUp.product_id == Product.id)
        .where(FollowUp.customer_id == customer_id)
        .order_by(FollowUp.follow_up_date.desc())
    )
    rows = result.all()
    return [
        {
            "id": f.id,
            "customer_id": f.customer_id,
            "product_id": f.product_id,
            "contact_type": f.contact_type,
            "content": f.content,
            "follow_up_date": f.follow_up_date.isoformat(),
            "next_action": f.next_action,
            "created_at": f.created_at.isoformat(),
            "product_name": p.name if p else None,
        }
        for f, p in rows
    ]


@router.post("/{customer_id}/follow-ups", status_code=201)
async def add_customer_follow_up(customer_id: str, body: FollowUpCreate, _user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Customer).where(Customer.id == customer_id))
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Customer not found")

    follow_up = FollowUp(customer_id=customer_id, **body.model_dump())
    db.add(follow_up)
    await db.commit()
    await db.refresh(follow_up)
    return {
        "id": follow_up.id,
        "customer_id": follow_up.customer_id,
        "content": follow_up.content,
        "follow_up_date": follow_up.follow_up_date.isoformat(),
    }
