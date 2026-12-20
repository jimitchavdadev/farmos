import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis_client import cache_get_json, cache_set_json
from app.models.field import CropCycle, Field
from app.models.finance import Expense, HarvestRecord
from app.models.operations import InputItem


async def compute_farm_performance(
    db: AsyncSession, farm_id: int, use_cache: bool = True
) -> dict[str, Any]:
    cache_key = f"farmos:kpi:{farm_id}"
    if use_cache:
        cached = await cache_get_json(cache_key)
        if cached:
            return json.loads(cached)

    fields = (await db.scalars(select(Field).where(Field.farm_id == farm_id))).all()
    field_ids = [f.id for f in fields]
    total_area_ha = round(sum(f.area_ha for f in fields), 2)

    cycles = []
    harvests = []
    if field_ids:
        cycles = (
            await db.scalars(select(CropCycle).where(CropCycle.field_id.in_(field_ids)))
        ).all()
        harvests = (
            await db.scalars(select(HarvestRecord).where(HarvestRecord.field_id.in_(field_ids)))
        ).all()

    expenses = (await db.scalars(select(Expense).where(Expense.farm_id == farm_id))).all()
    inputs = (await db.scalars(select(InputItem).where(InputItem.farm_id == farm_id))).all()

    total_expenses = round(sum(e.amount for e in expenses), 2)
    total_harvest_kg = round(sum(h.quantity_kg for h in harvests), 2)
    total_revenue = round(sum(h.quantity_kg * h.unit_price for h in harvests), 2)
    gross_margin = round(total_revenue - total_expenses, 2)
    low_stock_items = [
        {"id": i.id, "name": i.name, "quantity_on_hand": i.quantity_on_hand, "unit": i.unit}
        for i in inputs
        if i.quantity_on_hand <= i.reorder_threshold
    ]

    expense_breakdown: dict[str, float] = {}
    for exp in expenses:
        expense_breakdown[exp.category] = round(
            expense_breakdown.get(exp.category, 0.0) + exp.amount, 2
        )

    field_perf = []
    for f in fields:
        f_exp = round(sum(e.amount for e in expenses if e.field_id == f.id), 2)
        f_rev = round(sum(h.quantity_kg * h.unit_price for h in harvests if h.field_id == f.id), 2)
        f_kg = round(sum(h.quantity_kg for h in harvests if h.field_id == f.id), 2)
        field_perf.append(
            {
                "field_id": f.id,
                "field_name": f.name,
                "area_ha": f.area_ha,
                "expenses": f_exp,
                "revenue": f_rev,
                "harvest_kg": f_kg,
                "margin": round(f_rev - f_exp, 2),
            }
        )

    result = {
        "farm_id": farm_id,
        "total_area_ha": total_area_ha,
        "field_count": len(fields),
        "active_cycles": sum(1 for c in cycles if c.status == "active"),
        "total_expenses": total_expenses,
        "total_harvest_kg": total_harvest_kg,
        "total_revenue": total_revenue,
        "gross_margin": gross_margin,
        "cost_per_ha": round(total_expenses / total_area_ha, 2) if total_area_ha > 0 else 0.0,
        "yield_per_ha": round(total_harvest_kg / total_area_ha, 2) if total_area_ha > 0 else 0.0,
        "low_stock_count": len(low_stock_items),
        "low_stock_items": low_stock_items,
        "expense_breakdown": expense_breakdown,
        "field_performance": field_perf,
    }
    await cache_set_json(cache_key, json.dumps(result), ttl_seconds=60)
    return result
