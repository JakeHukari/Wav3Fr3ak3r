from fastapi import APIRouter

from .devices import router as devices_router
from .scan import router as scan_router
from .websocket import router as websocket_router

api_router = APIRouter()

api_router.include_router(devices_router, prefix="/devices", tags=["devices"])
api_router.include_router(scan_router, prefix="/scan", tags=["scanning"])
api_router.include_router(websocket_router, prefix="/ws", tags=["websocket"])

__all__ = ["api_router"]
