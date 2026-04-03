from datetime import date, datetime

from pydantic import BaseModel


class ProductBase(BaseModel):
    name: str
    code: str
    type: str
    status: str
    nav: float = 1.0
    nav_date: date | None = None
    inception_date: date | None = None
    inception_size: float | None = None
    current_size: float | None = None
    fund_manager: str | None = None
    risk_level: str | None = None
    management_fee: float | None = None
    description: str | None = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: str | None = None
    type: str | None = None
    status: str | None = None
    nav: float | None = None
    nav_date: date | None = None
    current_size: float | None = None
    fund_manager: str | None = None
    risk_level: str | None = None
    management_fee: float | None = None
    description: str | None = None


class ProductResponse(ProductBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
