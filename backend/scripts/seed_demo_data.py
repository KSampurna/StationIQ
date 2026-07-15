"""Idempotent demo-data seed script (safe to re-run — used by `docker-compose.yml`'s backend
command: `alembic upgrade head && python scripts/seed_demo_data.py && uvicorn ...`).

Seeds: 6 categories, 5 brands, ~20 products (SKUs/barcodes/prices/specs), matching `inventory` rows
(mix of in-stock/low-stock/out-of-stock), and `settings` rows — chosen specifically so every example
chatbot query in the PRD is answerable:
  "Do you have A4 notebooks?"        -> Camlin/Classmate A4 notebooks
  "How much is a Camlin pencil?"     -> Camlin HB Pencil (Pack of 10)
  "What are your store timings?"     -> settings.store_timings
  "What payment methods do you accept?" -> settings.accepted_payment_methods
  "Show all geometry boxes."         -> 3 Geometry Boxes products
  "Do you have products under ₹100?" -> ~10 products priced under 100
  "Show available sketch pens."      -> 2 of 3 sketch pens in stock
  "What categories do you sell?"     -> the 6 seeded categories
"""
from __future__ import annotations

import asyncio
import re
import sys
from decimal import Decimal
from pathlib import Path

# Allow running as `python scripts/seed_demo_data.py` from backend/ without installing the package.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import configure_logging, get_logger
from app.db.base import get_engine, get_session_factory
from app.modules.catalog.infrastructure.models import BrandModel, CategoryModel, ProductModel
from app.modules.inventory.infrastructure.models import InventoryModel
from app.modules.settings.infrastructure.models import SettingModel

configure_logging()
logger = get_logger(__name__)


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


CATEGORIES = [
    {"name": "Notebooks", "description": "Ruled, unruled, and long notebooks for school and office"},
    {"name": "Pens & Pencils", "description": "Ball pens, gel pens, pencils, and sketch pens"},
    {"name": "Geometry Boxes", "description": "Compass, divider, and ruler sets"},
    {"name": "Art Supplies", "description": "Crayons, oil pastels, and watercolor sets"},
    {"name": "Files & Folders", "description": "Document storage and organization"},
    {"name": "Office Supplies", "description": "Staplers, correction pens, and desk essentials"},
]

BRANDS = ["Camlin", "Classmate", "Natraj", "Faber-Castell", "Apsara"]

# (sku, barcode_suffix, name, category_name, brand_name, price, discount_percent, specs,
#  available_quantity, reorder_threshold)
PRODUCTS: list[tuple] = [
    ("CAM-NB-A4-200", "00001", "Camlin A4 Notebook 200pg", "Notebooks", "Camlin", "95.00", "10",
     {"size": "A4", "pages": 200, "ruling": "single-line"}, 48, 10),
    ("CLM-NB-A4-172", "00002", "Classmate A4 Notebook 172pg", "Notebooks", "Classmate", "60.00", "0",
     {"size": "A4", "pages": 172, "ruling": "single-line"}, 60, 10),
    ("CLM-NB-A5-100", "00003", "Classmate A5 Notebook 100pg", "Notebooks", "Classmate", "35.00", "0",
     {"size": "A5", "pages": 100, "ruling": "single-line"}, 5, 10),
    ("CAM-NB-LN-172", "00004", "Camlin Long Notebook 172pg", "Notebooks", "Camlin", "45.00", "0",
     {"size": "long", "pages": 172, "ruling": "single-line"}, 0, 10),
    ("CAM-PN-HB-10", "00005", "Camlin HB Pencil (Pack of 10)", "Pens & Pencils", "Camlin", "40.00", "0",
     {"type": "HB", "pack_size": 10}, 100, 15),
    ("NTJ-PN-HB-10", "00006", "Natraj HB Pencil (Pack of 10)", "Pens & Pencils", "Natraj", "35.00", "0",
     {"type": "HB", "pack_size": 10}, 90, 15),
    ("CAM-SK-12", "00007", "Camlin Sketch Pen Set 12 Shades", "Pens & Pencils", "Camlin", "85.00", "0",
     {"shades": 12}, 30, 10),
    ("FC-SK-24", "00008", "Faber-Castell Sketch Pen Set 24 Shades", "Pens & Pencils", "Faber-Castell",
     "150.00", "5", {"shades": 24}, 4, 10),
    ("APS-SK-10", "00009", "Apsara Sketch Pens Set 10 Shades", "Pens & Pencils", "Apsara", "70.00", "0",
     {"shades": 10}, 0, 10),
    ("CLM-PN-GEL-BLU", "00010", "Classmate Gel Pen Blue", "Pens & Pencils", "Classmate", "20.00", "0",
     {"color": "blue", "tip_mm": 0.7}, 200, 20),
    ("CAM-GEO-STD", "00011", "Camlin Geometry Box Set", "Geometry Boxes", "Camlin", "120.00", "0",
     {"pieces": 8}, 25, 10),
    ("NTJ-GEO-CMP", "00012", "Natraj Geometry Box Compact", "Geometry Boxes", "Natraj", "90.00", "0",
     {"pieces": 6}, 8, 10),
    ("FC-GEO-PRM", "00013", "Faber-Castell Geometry Box Premium", "Geometry Boxes", "Faber-Castell",
     "250.00", "15", {"pieces": 10}, 12, 5),
    ("CAM-ART-OP25", "00014", "Camlin Oil Pastels 25 Shades", "Art Supplies", "Camlin", "110.00", "0",
     {"shades": 25}, 35, 10),
    ("FC-ART-WC12", "00015", "Faber-Castell Watercolor Set 12", "Art Supplies", "Faber-Castell", "180.00",
     "0", {"shades": 12}, 20, 10),
    ("APS-ART-CR12", "00016", "Apsara Crayons 12 Shades", "Art Supplies", "Apsara", "55.00", "0",
     {"shades": 12}, 70, 15),
    ("CLM-FF-A4", "00017", "Classmate File Folder A4", "Files & Folders", "Classmate", "25.00", "0",
     {"size": "A4"}, 150, 20),
    ("CAM-FF-BOX", "00018", "Camlin Box File", "Files & Folders", "Camlin", "65.00", "0",
     {"size": "FS"}, 40, 10),
    ("NTJ-OFF-STPL", "00019", "Natraj Stapler Standard", "Office Supplies", "Natraj", "75.00", "0",
     {"staples_capacity": 20}, 3, 10),
    ("CAM-OFF-CORR", "00020", "Camlin Correction Pen", "Office Supplies", "Camlin", "30.00", "0",
     {"volume_ml": 9}, 80, 15),
]

SETTINGS = {
    "store_name": "StationIQ",
    "store_timings": {
        "mon_sat": "9:00 AM - 8:00 PM",
        "sun": "10:00 AM - 6:00 PM",
    },
    "accepted_payment_methods": ["upi", "credit_card", "debit_card", "cod"],
    "support_contact": {"phone": "+91-98765-43210", "email": "support@stationiq.example"},
}


async def seed_categories(session: AsyncSession) -> dict[str, int]:
    for cat in CATEGORIES:
        slug = slugify(cat["name"])
        stmt = (
            pg_insert(CategoryModel)
            .values(name=cat["name"], slug=slug, description=cat["description"])
            .on_conflict_do_update(
                index_elements=[CategoryModel.slug],
                set_={"name": cat["name"], "description": cat["description"]},
            )
        )
        await session.execute(stmt)
    await session.commit()

    rows = (await session.execute(select(CategoryModel.id, CategoryModel.name))).all()
    return {name: id_ for id_, name in rows}


async def seed_brands(session: AsyncSession) -> dict[str, int]:
    for brand_name in BRANDS:
        slug = slugify(brand_name)
        stmt = (
            pg_insert(BrandModel)
            .values(name=brand_name, slug=slug)
            .on_conflict_do_update(index_elements=[BrandModel.slug], set_={"name": brand_name})
        )
        await session.execute(stmt)
    await session.commit()

    rows = (await session.execute(select(BrandModel.id, BrandModel.name))).all()
    return {name: id_ for id_, name in rows}


async def seed_products(session: AsyncSession, category_ids: dict[str, int], brand_ids: dict[str, int]) -> None:
    for (
        sku, barcode_suffix, name, category_name, brand_name, price, discount_percent, specs,
        available_quantity, reorder_threshold,
    ) in PRODUCTS:
        slug = slugify(name)
        barcode = f"890123{barcode_suffix}0"
        stmt = (
            pg_insert(ProductModel)
            .values(
                sku=sku,
                barcode=barcode,
                name=name,
                slug=slug,
                description=f"{name} — {category_name.lower()} by {brand_name}.",
                specifications=specs,
                category_id=category_ids[category_name],
                brand_id=brand_ids[brand_name],
                price=Decimal(price),
                discount_percent=Decimal(discount_percent),
                tax_rate=Decimal("5"),
                is_active=True,
            )
            .on_conflict_do_update(
                index_elements=[ProductModel.sku],
                set_={
                    "name": name,
                    "slug": slug,
                    "category_id": category_ids[category_name],
                    "brand_id": brand_ids[brand_name],
                    "price": Decimal(price),
                    "discount_percent": Decimal(discount_percent),
                    "specifications": specs,
                    "is_active": True,
                },
            )
        )
        await session.execute(stmt)
    await session.commit()

    product_rows = (await session.execute(select(ProductModel.id, ProductModel.sku))).all()
    product_id_by_sku = {sku: id_ for id_, sku in product_rows}

    for (
        sku, _barcode_suffix, _name, _category_name, _brand_name, _price, _discount_percent, _specs,
        available_quantity, reorder_threshold,
    ) in PRODUCTS:
        product_id = product_id_by_sku[sku]
        stmt = (
            pg_insert(InventoryModel)
            .values(
                product_id=product_id,
                quantity_available=available_quantity,
                quantity_reserved=0,
                reorder_threshold=reorder_threshold,
            )
            .on_conflict_do_update(
                index_elements=[InventoryModel.product_id],
                set_={"quantity_available": available_quantity, "reorder_threshold": reorder_threshold},
            )
        )
        await session.execute(stmt)
    await session.commit()


async def seed_settings(session: AsyncSession) -> None:
    for key, value in SETTINGS.items():
        stmt = (
            pg_insert(SettingModel)
            .values(key=key, value=value)
            .on_conflict_do_update(index_elements=[SettingModel.key], set_={"value": value})
        )
        await session.execute(stmt)
    await session.commit()


async def main() -> None:
    session_factory = get_session_factory()
    async with session_factory() as session:
        logger.info("seed_start")
        category_ids = await seed_categories(session)
        brand_ids = await seed_brands(session)
        await seed_products(session, category_ids, brand_ids)
        await seed_settings(session)
        logger.info(
            "seed_complete",
            categories=len(category_ids),
            brands=len(brand_ids),
            products=len(PRODUCTS),
        )
    await get_engine().dispose()


if __name__ == "__main__":
    asyncio.run(main())
