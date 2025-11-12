from typing import Dict, List, Optional
from loguru import logger
import asyncio

from .base import BaseDevice
from .wifi_pineapple import WiFiPineapple
from .yard_stick import YardStickOne
from .crazy_radio import CrazyRadio, CrazyRadioPA
from app.models import DeviceInfo, DeviceType, DeviceCommand, DeviceResponse, ScanConfig


class DeviceManager:
    """Centralized manager for all RF devices"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return

        self.devices: Dict[str, BaseDevice] = {}
        self._lock = asyncio.Lock()
        self._initialized = True
        logger.info("Device Manager initialized")

    async def add_device(self, device: BaseDevice) -> bool:
        """Add a device to the manager"""
        async with self._lock:
            if device.device_id in self.devices:
                logger.warning(f"Device {device.device_id} already exists")
                return False

            self.devices[device.device_id] = device
            logger.info(f"Added device: {device.device_id} ({device.name})")
            return True

    async def remove_device(self, device_id: str) -> bool:
        """Remove a device from the manager"""
        async with self._lock:
            if device_id not in self.devices:
                logger.warning(f"Device {device_id} not found")
                return False

            device = self.devices[device_id]

            # Disconnect if connected
            if device.is_connected():
                await device.disconnect()

            del self.devices[device_id]
            logger.info(f"Removed device: {device_id}")
            return True

    async def get_device(self, device_id: str) -> Optional[BaseDevice]:
        """Get a device by ID"""
        return self.devices.get(device_id)

    async def list_devices(self) -> List[DeviceInfo]:
        """List all registered devices"""
        return [device.to_device_info() for device in self.devices.values()]

    async def connect_device(self, device_id: str) -> bool:
        """Connect to a device"""
        device = await self.get_device(device_id)
        if not device:
            logger.error(f"Device {device_id} not found")
            return False

        return await device.connect()

    async def disconnect_device(self, device_id: str) -> bool:
        """Disconnect from a device"""
        device = await self.get_device(device_id)
        if not device:
            logger.error(f"Device {device_id} not found")
            return False

        return await device.disconnect()

    async def send_command(self, command: DeviceCommand) -> DeviceResponse:
        """Send a command to a device"""
        device = await self.get_device(command.device_id)

        if not device:
            return DeviceResponse(
                device_id=command.device_id,
                command=command.command,
                success=False,
                error="Device not found"
            )

        if not device.is_connected():
            return DeviceResponse(
                device_id=command.device_id,
                command=command.command,
                success=False,
                error="Device not connected"
            )

        try:
            result = await device.send_command(command.command, command.parameters)
            return DeviceResponse(
                device_id=command.device_id,
                command=command.command,
                success=True,
                data=result
            )
        except Exception as e:
            logger.error(f"Error sending command to {command.device_id}: {e}")
            return DeviceResponse(
                device_id=command.device_id,
                command=command.command,
                success=False,
                error=str(e)
            )

    async def start_scan(self, device_id: str, config: ScanConfig) -> bool:
        """Start scanning on a device"""
        device = await self.get_device(device_id)
        if not device:
            return False

        return await device.start_scan(config)

    async def stop_scan(self, device_id: str) -> bool:
        """Stop scanning on a device"""
        device = await self.get_device(device_id)
        if not device:
            return False

        return await device.stop_scan(config)

    async def get_scan_results(self, device_id: str):
        """Get scan results from a device"""
        device = await self.get_device(device_id)
        if not device:
            return []

        return await device.get_scan_results()

    async def connect_all(self) -> Dict[str, bool]:
        """Connect to all registered devices"""
        results = {}
        tasks = []

        for device_id, device in self.devices.items():
            if not device.is_connected():
                tasks.append((device_id, device.connect()))

        if tasks:
            for device_id, task in tasks:
                results[device_id] = await task

        return results

    async def disconnect_all(self) -> Dict[str, bool]:
        """Disconnect from all devices"""
        results = {}
        tasks = []

        for device_id, device in self.devices.items():
            if device.is_connected():
                tasks.append((device_id, device.disconnect()))

        if tasks:
            for device_id, task in tasks:
                results[device_id] = await task

        return results

    async def health_check_all(self) -> Dict[str, bool]:
        """Perform health check on all devices"""
        results = {}

        for device_id, device in self.devices.items():
            results[device_id] = await device.health_check()

        return results

    async def auto_discover(self) -> List[str]:
        """Auto-discover connected devices"""
        discovered = []

        # Try to discover Yard Stick One
        try:
            yard_stick = YardStickOne(f"yardstick-auto", None)
            if await yard_stick.connect():
                await self.add_device(yard_stick)
                discovered.append(yard_stick.device_id)
        except Exception as e:
            logger.debug(f"Yard Stick One not found: {e}")

        # Try to discover Crazy Radio
        try:
            crazy_radio = CrazyRadio(f"crazyradio-auto")
            if await crazy_radio.connect():
                await self.add_device(crazy_radio)
                discovered.append(crazy_radio.device_id)
        except Exception as e:
            logger.debug(f"Crazy Radio not found: {e}")

        # Try to discover Crazy Radio PA
        try:
            crazy_radio_pa = CrazyRadioPA(f"crazyradio-pa-auto")
            if await crazy_radio_pa.connect():
                await self.add_device(crazy_radio_pa)
                discovered.append(crazy_radio_pa.device_id)
        except Exception as e:
            logger.debug(f"Crazy Radio PA not found: {e}")

        logger.info(f"Auto-discovered {len(discovered)} devices: {discovered}")
        return discovered


# Global device manager instance
device_manager = DeviceManager()
