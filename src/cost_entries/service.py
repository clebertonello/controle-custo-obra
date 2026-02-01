# src/cost_entries/service.py
from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.app.models import Category, CostEntry, Project, Vendor
from src.app.schemas import CostEntryCreate, CostEntryUpdate


def _norm_vendor_name(name: str) -> str:
    return name.strip().title() if name else ""


def _get_or_create_vendor(
    db: Session,
    *,
    user_id: uuid.UUID,
    vendor_name: str,
    vendor_doc: Optional[str] = None,
    vendor_phone: Optional[str] = None,
) -> Vendor:
    norm_name = _norm_vendor_name(vendor_name)
    if not norm_name:
        return None
    
    q = select(Vendor).where(
        (Vendor.user_id == user_id) & (Vendor.name == norm_name)
    )
    vendor = db.execute(q).scalar_one_or_none()
    
    if not vendor:
        vendor = Vendor(
            user_id=user_id,
            name=norm_name,
            doc=vendor_doc,
            phone=vendor_phone,
        )
        db.add(vendor)
        db.flush()
    
    return vendor


def _norm_category_name(name: str) -> str:
    return name.strip().title() if name else ""


def _get_or_create_category(
    db: Session,
    *,
    user_id: uuid.UUID,
    category_name: str,
) -> Category:
    norm_name = _norm_category_name(category_name)
    if not norm_name:
        raise ValueError("category_name inválido")
    
    q = select(Category).where(
        (Category.user_id == user_id) & (Category.name == norm_name)
    )
    category = db.execute(q).scalar_one_or_none()
    
    if not category:
        category = Category(
            user_id=user_id,
            name=norm_name,
            is_active=True,
            sort_order=0,
        )
        db.add(category)
        db.flush()
    
    return category


def _compute_total_price(
    quantity: Optional[Decimal],
    unit_price: Optional[Decimal],
    total_price: Optional[Decimal],
) -> Decimal:
    """
    Se total_price foi explicitamente enviado, usa aquele.
    Senão, se quantity e unit_price existem, multiplica.
    Senão, usa total_price (mesmo que None).
    """
    if total_price is not None:
        return Decimal(str(total_price))
    
    if quantity is not None and unit_price is not None:
        return Decimal(str(quantity)) * Decimal(str(unit_price))
    
    return Decimal("0.00")


def create_cost_entry(db: Session, data: CostEntryCreate) -> CostEntry:
    # Validar project
    project = db.get(Project, data.project_id)
    if not project or project.user_id != data.user_id:
        raise ValueError("project_id inválido para este user_id")

    # Categoria: sempre por nome (será criada se não existir)
    if not data.category_name or not data.category_name.strip():
        raise ValueError("Informe category_name")
    
    cat = _get_or_create_category(
        db, 
        user_id=data.user_id, 
        category_name=data.category_name
    )
    category_id = cat.id

    # Fornecedor: opcional
    vendor_id = None
    if data.vendor_name and data.vendor_name.strip():
        vendor = _get_or_create_vendor(
            db,
            user_id=data.user_id,
            vendor_name=data.vendor_name,
            vendor_doc=data.vendor_doc,
            vendor_phone=data.vendor_phone,
        )
        vendor_id = vendor.id if vendor else None

    total = _compute_total_price(
        quantity=data.quantity,
        unit_price=data.unit_price,
        total_price=data.total_price,
    )

    entry = CostEntry(
        user_id=data.user_id,
        project_id=data.project_id,
        category_id=category_id,
        entry_date=data.entry_date,
        description=data.description.strip(),
        entry_type=data.entry_type,
        quantity=data.quantity,
        unit_price=data.unit_price,
        total_price=total,
        vendor_id=vendor_id,
        payment_method=data.payment_method.strip() if data.payment_method else None,
        payment_status="paid",
        notes=None,
    )
    db.add(entry)
    db.flush()
    return entry


def list_cost_entries(
    db: Session,
    *,
    user_id: uuid.UUID,
    project_id: uuid.UUID,
    limit: int = 50,
    offset: int = 0,
) -> list[CostEntry]:
    q = (
        select(CostEntry)
        .where((CostEntry.user_id == user_id) & (CostEntry.project_id == project_id))
        .order_by(CostEntry.entry_date.desc())
        .limit(limit)
        .offset(offset)
    )
    entries = list(db.execute(q).scalars().all())
    
    # Garantir que os relacionamentos são carregados
    for entry in entries:
        db.refresh(entry, ['category', 'vendor'])
    
    return entries


def get_cost_entry(db: Session, entry_id: uuid.UUID) -> CostEntry | None:
    entry = db.get(CostEntry, entry_id)
    if entry:
        db.refresh(entry, ['category', 'vendor'])
    return entry


def update_cost_entry(
    db: Session,
    *,
    user_id: uuid.UUID,
    entry_id: uuid.UUID,
    patch: CostEntryUpdate,
) -> CostEntry:
    entry = db.get(CostEntry, entry_id)
    if not entry:
        raise ValueError("cost_entry não encontrado")
    if entry.user_id != user_id:
        raise ValueError("cost_entry não pertence a este usuário")

    data = patch.model_dump(exclude_unset=True)

    # Trocar de project
    if "project_id" in data and data["project_id"] is not None:
        proj = db.get(Project, data["project_id"])
        if not proj or proj.user_id != user_id:
            raise ValueError("project_id inválido para este user_id")
        entry.project_id = data["project_id"]

    # Trocar de category por name
    if "category_name" in data and data["category_name"] is not None:
        cname = data.get("category_name")
        if cname.strip() == "":
            raise ValueError("category_name vazio não é válido")
        cat = _get_or_create_category(db, user_id=user_id, category_name=cname)
        entry.category_id = cat.id

    # Campos simples
    for key in [
        "entry_date",
        "description",
        "entry_type",
        "quantity",
        "unit_price",
        "payment_method",
    ]:
        if key in data:
            val = data[key]
            if isinstance(val, str):
                val = val.strip()
                if val == "":
                    val = None if key in {"payment_method"} else ""
            setattr(entry, key, val)

    # Fornecedor (vendor)
    if "vendor_name" in data:
        vname = data.get("vendor_name")
        if vname is None or vname.strip() == "":
            entry.vendor_id = None
        else:
            v = _get_or_create_vendor(
                db,
                user_id=user_id,
                vendor_name=vname,
                vendor_doc=data.get("vendor_doc"),
                vendor_phone=data.get("vendor_phone"),
            )
            entry.vendor_id = v.id if v else None

    # Valores: total_price vs (quantity * unit_price)
    qty = data.get("quantity", entry.quantity)
    uprice = data.get("unit_price", entry.unit_price)
    tprice = data.get("total_price", None)

    if "total_price" in data:
        entry.total_price = _compute_total_price(quantity=qty, unit_price=uprice, total_price=tprice)
    else:
        if ("quantity" in data or "unit_price" in data) and qty is not None and uprice is not None:
            entry.total_price = _compute_total_price(quantity=qty, unit_price=uprice, total_price=None)

    db.add(entry)
    db.flush()
    return entry


def delete_cost_entry(db: Session, entry_id: uuid.UUID) -> None:
    entry = db.get(CostEntry, entry_id)
    if entry:
        db.delete(entry)
        db.flush()