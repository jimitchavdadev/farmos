import asyncio
import json

from sqlalchemy import select

from app.core.database import AsyncSessionLocal
from app.core.redis_client import cache_set_json
from app.models.operations import InputItem
from app.services.analytics_service import compute_farm_performance
from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, max_retries=3)
def refresh_farm_kpis_task(self, farm_id: int) -> dict:
    try:
        return asyncio.run(_refresh_kpis(farm_id))
    except Exception as exc:
        raise self.retry(exc=exc)


async def _refresh_kpis(farm_id: int) -> dict:
    async with AsyncSessionLocal() as session:
        return await compute_farm_performance(session, farm_id, use_cache=False)


@celery_app.task(bind=True, max_retries=3)
def scan_low_stock_alerts_task(self, farm_id: int) -> list[dict]:
    try:
        return asyncio.run(_scan_low_stock(farm_id))
    except Exception as exc:
        raise self.retry(exc=exc)


async def _scan_low_stock(farm_id: int) -> list[dict]:
    async with AsyncSessionLocal() as session:
        items = (await session.scalars(select(InputItem).where(InputItem.farm_id == farm_id))).all()
        alerts = [
            {
                "input_id": item.id,
                "name": item.name,
                "quantity_on_hand": item.quantity_on_hand,
                "reorder_threshold": item.reorder_threshold,
            }
            for item in items
            if item.quantity_on_hand <= item.reorder_threshold
        ]
        await cache_set_json(f"farmos:alerts:{farm_id}", json.dumps(alerts), ttl_seconds=300)
        return alerts
