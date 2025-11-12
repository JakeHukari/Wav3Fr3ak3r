from fastapi import APIRouter, HTTPException, status
from typing import List, Dict, Any
from pydantic import BaseModel

from app.devices.manager import device_manager
from app.devices import WiFiPineapple, YardStickOne, CrazyRadio, CrazyRadioPA
from app.models import DeviceInfo, DeviceCommand, DeviceResponse

router = APIRouter()


class AddDeviceRequest(BaseModel):
    """Request to add a new device"""
    device_type: str
    device_id: str
    name: str
    config: Dict[str, Any] = {}


@router.get("/", response_model=List[DeviceInfo])
async def list_devices():
    """List all registered devices"""
    return await device_manager.list_devices()


@router.post("/", status_code=status.HTTP_201_CREATED)
async def add_device(request: AddDeviceRequest):
    """Add a new device to the system"""
    device = None

    try:
        if request.device_type == "wifi_pineapple":
            host = request.config.get("host")
            api_key = request.config.get("api_key")
            if not host:
                raise HTTPException(status_code=400, detail="WiFi Pineapple requires 'host' in config")
            device = WiFiPineapple(request.device_id, host, api_key)

        elif request.device_type == "yard_stick_one":
            serial_port = request.config.get("serial_port")
            device = YardStickOne(request.device_id, serial_port)

        elif request.device_type == "crazy_radio":
            device = CrazyRadio(request.device_id)

        elif request.device_type == "crazy_radio_pa":
            device = CrazyRadioPA(request.device_id)

        else:
            raise HTTPException(status_code=400, detail=f"Unknown device type: {request.device_type}")

        success = await device_manager.add_device(device)

        if not success:
            raise HTTPException(status_code=409, detail="Device already exists")

        return {"success": True, "device_id": request.device_id, "message": "Device added successfully"}

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{device_id}")
async def remove_device(device_id: str):
    """Remove a device from the system"""
    success = await device_manager.remove_device(device_id)

    if not success:
        raise HTTPException(status_code=404, detail="Device not found")

    return {"success": True, "message": "Device removed successfully"}


@router.get("/{device_id}", response_model=DeviceInfo)
async def get_device(device_id: str):
    """Get information about a specific device"""
    device = await device_manager.get_device(device_id)

    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    return await device.get_info()


@router.post("/{device_id}/connect")
async def connect_device(device_id: str):
    """Connect to a device"""
    success = await device_manager.connect_device(device_id)

    if not success:
        raise HTTPException(status_code=500, detail="Failed to connect to device")

    return {"success": True, "message": "Device connected successfully"}


@router.post("/{device_id}/disconnect")
async def disconnect_device(device_id: str):
    """Disconnect from a device"""
    success = await device_manager.disconnect_device(device_id)

    if not success:
        raise HTTPException(status_code=500, detail="Failed to disconnect from device")

    return {"success": True, "message": "Device disconnected successfully"}


@router.post("/{device_id}/command", response_model=DeviceResponse)
async def send_command(device_id: str, command: DeviceCommand):
    """Send a command to a device"""
    command.device_id = device_id  # Ensure device_id matches
    response = await device_manager.send_command(command)

    if not response.success:
        raise HTTPException(status_code=500, detail=response.error)

    return response


@router.post("/discover")
async def auto_discover():
    """Auto-discover connected devices"""
    discovered = await device_manager.auto_discover()
    return {
        "success": True,
        "discovered_count": len(discovered),
        "device_ids": discovered
    }


@router.post("/connect-all")
async def connect_all():
    """Connect to all registered devices"""
    results = await device_manager.connect_all()
    return {"success": True, "results": results}


@router.post("/disconnect-all")
async def disconnect_all():
    """Disconnect from all devices"""
    results = await device_manager.disconnect_all()
    return {"success": True, "results": results}


@router.get("/health")
async def health_check():
    """Perform health check on all devices"""
    results = await device_manager.health_check_all()
    return {"success": True, "health": results}
