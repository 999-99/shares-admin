from datetime import date, datetime

from pydantic import BaseModel


class CustomerBase(BaseModel):
    name: str
    phone: str | None = None
    email: str | None = None
    company: str | None = None
    title: str | None = None
    risk_preference: str | None = None
    total_assets: float = 0
    channel: str | None = None
    sales_person: str | None = None
    tags: list[str] | None = None


class CustomerCreate(CustomerBase):
    pass


class CustomerResponse(CustomerBase):
    id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class HoldingBase(BaseModel):
    product_id: str
    shares: float | None = None
    amount: float | None = None
    purchase_date: date | None = None
    status: str = "holding"


class HoldingCreate(HoldingBase):
    pass


class HoldingResponse(HoldingBase):
    id: str
    customer_id: str
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class HoldingWithProduct(HoldingResponse):
    product_name: str | None = None
    product_code: str | None = None
    product_type: str | None = None
    product_nav: float | None = None


class HoldingWithCustomer(HoldingResponse):
    customer_name: str | None = None
    customer_company: str | None = None


class FollowUpBase(BaseModel):
    product_id: str | None = None
    contact_type: str
    content: str
    follow_up_date: date
    next_action: str | None = None


class FollowUpCreate(FollowUpBase):
    pass


class FollowUpResponse(FollowUpBase):
    id: str
    customer_id: str
    created_at: datetime
    product_name: str | None = None

    model_config = {"from_attributes": True}
