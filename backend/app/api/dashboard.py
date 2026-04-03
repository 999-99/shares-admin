from fastapi import APIRouter, Depends
from sqlalchemy import func, select, literal_column
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import get_current_user
from app.models.product import Product
from app.models.customer import Customer
from app.models.holding import Holding
from app.models.nav_history import NavHistory
from app.models.user import User

router = APIRouter()

PRODUCT_TYPE_LABELS = {
    "stock": "股票型",
    "bond": "债券型",
    "hybrid": "混合型",
    "money_market": "货币型",
    "index": "指数型",
    "qdii": "QDII",
}

PRODUCT_STATUS_LABELS = {
    "raising": "募集中",
    "open": "运作中",
    "closed": "封闭中",
    "liquidated": "已清盘",
}

RISK_PREFERENCE_LABELS = {
    "conservative": "保守型",
    "moderate": "稳健型",
    "aggressive": "进取型",
}


@router.get("/stats")
async def get_dashboard_stats(_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    total_products = (await db.execute(select(func.count(Product.id)))).scalar() or 0
    total_customers = (await db.execute(select(func.count(Customer.id)))).scalar() or 0

    active_products = (
        await db.execute(select(func.count(Product.id)).where(Product.status.in_(["open", "raising"])))
    ).scalar() or 0

    total_aum = (
        await db.execute(select(func.coalesce(func.sum(Product.current_size), 0).label("total")))
    ).scalar() or 0

    total_holdings_amount = (
        await db.execute(
            select(func.coalesce(func.sum(Holding.amount), 0))
            .where(Holding.status == "holding")
        )
    ).scalar() or 0

    aum_result = await db.execute(
        select(Product.type, func.coalesce(func.sum(Product.current_size), 0).label("total"))
        .where(Product.current_size > 0)
        .group_by(Product.type)
        .order_by(func.sum(Product.current_size).desc())
    )
    aum_by_type = [
        {"type": PRODUCT_TYPE_LABELS.get(row.type, row.type), "value": float(row.total)}
        for row in aum_result.all()
    ]

    status_result = await db.execute(
        select(Product.status, func.count(Product.id).label("count"))
        .group_by(Product.status)
    )
    products_by_status = [
        {"status": PRODUCT_STATUS_LABELS.get(row.status, row.status), "count": row.count}
        for row in status_result.all()
    ]

    top_result = await db.execute(
        select(Customer.name, func.coalesce(func.sum(Holding.amount), 0).label("total_amount"))
        .join(Holding, Customer.id == Holding.customer_id)
        .where(Holding.status == "holding")
        .group_by(Customer.id, Customer.name)
        .order_by(func.sum(Holding.amount).desc())
        .limit(5)
    )
    top_customers = [
        {"name": row.name, "total_amount": float(row.total_amount)}
        for row in top_result.all()
    ]

    monthly_result = await db.execute(
        select(
            func.to_char(Customer.created_at, "YYYY-MM").label("month"),
            func.count(Customer.id).label("count"),
        )
        .group_by(literal_column("month"))
        .order_by(literal_column("month"))
    )
    monthly_customers = [
        {"month": row.month, "count": row.count}
        for row in monthly_result.all()
    ]

    # Channel distribution
    channel_result = await db.execute(
        select(Customer.channel, func.count(Customer.id).label("count"))
        .where(Customer.channel.isnot(None))
        .group_by(Customer.channel)
        .order_by(func.count(Customer.id).desc())
    )
    channel_distribution = [
        {"channel": row.channel, "count": row.count}
        for row in channel_result.all()
    ]

    # Risk preference distribution
    risk_result = await db.execute(
        select(Customer.risk_preference, func.count(Customer.id).label("count"))
        .where(Customer.risk_preference.isnot(None))
        .group_by(Customer.risk_preference)
    )
    risk_distribution = [
        {"type": RISK_PREFERENCE_LABELS.get(row.risk_preference, row.risk_preference), "count": row.count}
        for row in risk_result.all()
    ]

    # NAV trends: monthly average NAV for top 5 products by size
    top_products_result = await db.execute(
        select(Product.id, Product.name)
        .where(Product.current_size > 0)
        .order_by(Product.current_size.desc())
        .limit(5)
    )
    top_product_rows = top_products_result.all()
    top_product_ids = [r.id for r in top_product_rows]
    top_product_names = {r.id: r.name for r in top_product_rows}

    nav_trends = []
    if top_product_ids:
        nav_result = await db.execute(
            select(
                NavHistory.product_id,
                func.to_char(NavHistory.nav_date, "YYYY-MM").label("month"),
                func.avg(NavHistory.nav).label("avg_nav"),
            )
            .where(NavHistory.product_id.in_(top_product_ids))
            .group_by(NavHistory.product_id, literal_column("month"))
            .order_by(literal_column("month"))
        )
        for row in nav_result.all():
            nav_trends.append({
                "product": top_product_names.get(row.product_id, "Unknown"),
                "month": row.month,
                "nav": round(float(row.avg_nav), 4),
            })

    # Monthly AUM trend from NAV history
    aum_trend_result = await db.execute(
        select(
            func.to_char(NavHistory.nav_date, "YYYY-MM").label("month"),
            func.sum(NavHistory.nav * Product.inception_size).label("estimated_aum"),
        )
        .join(Product, NavHistory.product_id == Product.id)
        .where(Product.inception_size > 0)
        .group_by(literal_column("month"))
        .order_by(literal_column("month"))
    )
    aum_monthly = [
        {"month": row.month, "aum": round(float(row.estimated_aum), 0)}
        for row in aum_trend_result.all()
    ]

    return {
        "total_products": total_products,
        "total_customers": total_customers,
        "total_aum": float(total_aum),
        "active_products": active_products,
        "total_holdings_amount": float(total_holdings_amount),
        "aum_by_type": aum_by_type,
        "products_by_status": products_by_status,
        "top_customers": top_customers,
        "monthly_customers": monthly_customers,
        "channel_distribution": channel_distribution,
        "risk_distribution": risk_distribution,
        "nav_trends": nav_trends,
        "aum_monthly": aum_monthly,
    }
