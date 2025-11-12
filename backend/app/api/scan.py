from fastapi import APIRouter, HTTPException
from typing import List

from app.devices.manager import device_manager
from app.models import ScanConfig, ScanResult

router = APIRouter()


@router.post("/{device_id}/start")
async def start_scan(device_id: str, config: ScanConfig):
    """Start frequency scanning on a device"""
    config.device_id = device_id  # Ensure device_id matches

    device = await device_manager.get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if not device.is_connected():
        raise HTTPException(status_code=400, detail="Device not connected")

    success = await device_manager.start_scan(device_id, config)

    if not success:
        raise HTTPException(status_code=500, detail="Failed to start scan")

    return {
        "success": True,
        "message": "Scan started",
        "config": config.dict()
    }


@router.post("/{device_id}/stop")
async def stop_scan(device_id: str):
    """Stop frequency scanning on a device"""
    device = await device_manager.get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    success = await device_manager.stop_scan(device_id)

    if not success:
        raise HTTPException(status_code=500, detail="Failed to stop scan")

    return {"success": True, "message": "Scan stopped"}


@router.get("/{device_id}/results", response_model=List[ScanResult])
async def get_scan_results(device_id: str):
    """Get scan results from a device"""
    device = await device_manager.get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    results = await device_manager.get_scan_results(device_id)
    return results


@router.post("/{device_id}/transmit")
async def transmit(device_id: str, frequency: float, data: str):
    """Transmit data on a specific frequency"""
    device = await device_manager.get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if not device.is_connected():
        raise HTTPException(status_code=400, detail="Device not connected")

    # Convert hex string to bytes
    try:
        data_bytes = bytes.fromhex(data)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid hex data")

    success = await device.transmit(frequency, data_bytes)

    if not success:
        raise HTTPException(status_code=500, detail="Failed to transmit")

    return {
        "success": True,
        "message": "Data transmitted",
        "frequency": frequency,
        "bytes_sent": len(data_bytes)
    }


@router.post("/{device_id}/receive")
async def receive(device_id: str, frequency: float, timeout: float = 5.0):
    """Receive data on a specific frequency"""
    device = await device_manager.get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")

    if not device.is_connected():
        raise HTTPException(status_code=400, detail="Device not connected")

    signal_data = await device.receive(frequency, timeout)

    if not signal_data:
        return {
            "success": True,
            "message": "No data received",
            "data": None
        }

    return {
        "success": True,
        "message": "Data received",
        "signal_data": signal_data.dict()
    }
