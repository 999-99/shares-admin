import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    code: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)
    type: Mapped[str] = mapped_column(String(20), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    nav: Mapped[float] = mapped_column(Numeric(10, 4), default=1.0)
    nav_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    inception_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    inception_size: Mapped[float | None] = mapped_column(Numeric(15, 2), nullable=True)
    current_size: Mapped[float | None] = mapped_column(Numeric(15, 2), nullable=True)
    fund_manager: Mapped[str | None] = mapped_column(String(100), nullable=True)
    risk_level: Mapped[str | None] = mapped_column(String(5), nullable=True)
    management_fee: Mapped[float | None] = mapped_column(Numeric(5, 4), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.now, onupdate=datetime.now)

    holdings: Mapped[list["Holding"]] = relationship("Holding", back_populates="product")
    follow_ups: Mapped[list["FollowUp"]] = relationship("FollowUp", back_populates="product")


from app.models.holding import Holding  # noqa: E402
from app.models.follow_up import FollowUp  # noqa: E402
