from fastapi import APIRouter

from domain import attribution_routes, chamber_routes, minute_routes, panel_routes

router = APIRouter()
for group in (chamber_routes, attribution_routes, panel_routes, minute_routes):
    router.include_router(group.router)
