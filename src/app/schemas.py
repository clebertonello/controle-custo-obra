# src/app/schemas.py
from __future__ import annotations

import uuid
from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    name: Optional[str] = None


class UserOut(BaseModel):
    id: uuid.UUID
    email: EmailStr
    name: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class ProjectCreate(BaseModel):
    user_id: uuid.UUID
    name: str = Field(min_length=1)
    status: str = Field(default='active')
    kind: str = Field(default='other')
    address: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    budget_total: Optional[Decimal] = None
    notes: Optional[str] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None
    kind: Optional[str] = None
    address: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    budget_total: Optional[Decimal] = None
    notes: Optional[str] = None


class ProjectOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    status: str
    kind: str
    address: Optional[str]
    start_date: Optional[date]
    end_date: Optional[date]
    budget_total: Optional[Decimal]
    notes: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CategoryCreate(BaseModel):
    user_id: uuid.UUID
    name: str = Field(min_length=1)
    sort_order: int = Field(default=0)


class CategoryUpdate(BaseModel):
    name: Optional[str] = None
    sort_order: Optional[int] = None


class CategoryOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    name: str
    is_active: bool
    sort_order: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CostEntryCreate(BaseModel):
    user_id: uuid.UUID
    project_id: uuid.UUID
    entry_date: date
    description: str
    entry_type: str  # 'goods' | 'service'
    category_name: str = Field(min_length=1)
    quantity: Optional[Decimal] = None
    unit_price: Optional[Decimal] = None
    total_price: Decimal
    vendor_name: Optional[str] = None
    vendor_doc: Optional[str] = None
    vendor_phone: Optional[str] = None
    payment_method: Optional[str] = None


class CostEntryOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    project_id: uuid.UUID
    entry_date: date
    description: str
    entry_type: str
    category_id: uuid.UUID
    category_name: Optional[str] = None
    quantity: Optional[Decimal] = None
    unit_price: Optional[Decimal] = None
    total_price: Decimal
    vendor_id: Optional[uuid.UUID] = None
    vendor_name: Optional[str] = None
    payment_method: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CostEntryUpdate(BaseModel):
    entry_date: Optional[date] = None
    description: Optional[str] = None
    entry_type: Optional[str] = None
    category_name: Optional[str] = None
    quantity: Optional[Decimal] = None
    unit_price: Optional[Decimal] = None
    total_price: Optional[Decimal] = None
    vendor_name: Optional[str] = None
    vendor_doc: Optional[str] = None
    vendor_phone: Optional[str] = None
    payment_method: Optional[str] = None


class CostEntryHomeRow(BaseModel):
    entry_date: date
    description: str
    entry_type: str
    project: str
    category: str
    vendor: Optional[str]
    quantity: Optional[Decimal]
    unit_price: Optional[Decimal]
    total_price: Decimal
    payment_method: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True