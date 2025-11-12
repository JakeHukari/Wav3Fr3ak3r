from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import asyncio
import json
from loguru import logger

from app.devices.manager import device_manager

router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections and broadcasts"""

    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self._broadcast_task = None

    async def connect(self, websocket: WebSocket):
        """Accept a new WebSocket connection"""
        await websocket.accept()
        self.active_connections.add(websocket)
        logger.info(f"WebSocket connected. Total connections: {len(self.active_connections)}")

        # Start broadcast task if not running
        if not self._broadcast_task or self._broadcast_task.done():
            self._broadcast_task = asyncio.create_task(self._broadcast_loop())

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection"""
        self.active_connections.discard(websocket)
        logger.info(f"WebSocket disconnected. Total connections: {len(self.active_connections)}")

    async def send_personal(self, message: dict, websocket: WebSocket):
        """Send a message to a specific client"""
        try:
            await websocket.send_json(message)
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")

    async def broadcast(self, message: dict):
        """Broadcast a message to all connected clients"""
        disconnected = set()

        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting to client: {e}")
                disconnected.add(connection)

        # Clean up disconnected clients
        for connection in disconnected:
            self.disconnect(connection)

    async def _broadcast_loop(self):
        """Background task to broadcast device updates"""
        while self.active_connections:
            try:
                # Get device status updates
                devices = await device_manager.list_devices()

                # Broadcast device updates
                await self.broadcast({
                    "type": "device_update",
                    "data": [device.dict() for device in devices]
                })

                # Wait before next update
                await asyncio.sleep(2)  # Update every 2 seconds

            except Exception as e:
                logger.error(f"Error in broadcast loop: {e}")
                await asyncio.sleep(5)

        logger.info("Broadcast loop stopped (no active connections)")


# Global connection manager
manager = ConnectionManager()


@router.websocket("/events")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time device events"""
    await manager.connect(websocket)

    try:
        while True:
            # Receive messages from client
            data = await websocket.receive_text()

            try:
                message = json.loads(data)
                await handle_client_message(websocket, message)
            except json.JSONDecodeError:
                await manager.send_personal(
                    {"type": "error", "message": "Invalid JSON"},
                    websocket
                )

    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)


async def handle_client_message(websocket: WebSocket, message: dict):
    """Handle messages from WebSocket clients"""
    msg_type = message.get("type")

    if msg_type == "ping":
        await manager.send_personal({"type": "pong"}, websocket)

    elif msg_type == "subscribe_device":
        device_id = message.get("device_id")
        # Start sending updates for specific device
        await manager.send_personal(
            {"type": "subscribed", "device_id": device_id},
            websocket
        )

    elif msg_type == "unsubscribe_device":
        device_id = message.get("device_id")
        await manager.send_personal(
            {"type": "unsubscribed", "device_id": device_id},
            websocket
        )

    elif msg_type == "get_scan_results":
        device_id = message.get("device_id")
        results = await device_manager.get_scan_results(device_id)
        await manager.send_personal(
            {
                "type": "scan_results",
                "device_id": device_id,
                "results": [r.dict() for r in results]
            },
            websocket
        )

    else:
        await manager.send_personal(
            {"type": "error", "message": f"Unknown message type: {msg_type}"},
            websocket
        )


@router.get("/status")
async def websocket_status():
    """Get WebSocket connection status"""
    return {
        "active_connections": len(manager.active_connections),
        "broadcast_active": manager._broadcast_task is not None and not manager._broadcast_task.done()
    }
