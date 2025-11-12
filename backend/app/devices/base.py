from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, List
from datetime import datetime
from loguru import logger

from app.models import DeviceInfo, DeviceStatus, DeviceType, SignalData, ScanConfig, ScanResult


class BaseDevice(ABC):
    """Base class for all RF devices"""

    def __init__(self, device_id: str, device_type: DeviceType, name: str):
        self.device_id = device_id
        self.device_type = device_type
        self.name = name
        self.status = DeviceStatus.DISCONNECTED
        self.serial_number: Optional[str] = None
        self.firmware_version: Optional[str] = None
        self.capabilities: List[str] = []
        self.metadata: Dict[str, Any] = {}
        self.last_seen: Optional[datetime] = None
        self._connection = None

    @abstractmethod
    async def connect(self) -> bool:
        """Connect to the device"""
        pass

    @abstractmethod
    async def disconnect(self) -> bool:
        """Disconnect from the device"""
        pass

    @abstractmethod
    async def get_info(self) -> DeviceInfo:
        """Get device information"""
        pass

    @abstractmethod
    async def send_command(self, command: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Send a command to the device"""
        pass

    @abstractmethod
    async def start_scan(self, config: ScanConfig) -> bool:
        """Start frequency scanning"""
        pass

    @abstractmethod
    async def stop_scan(self) -> bool:
        """Stop frequency scanning"""
        pass

    @abstractmethod
    async def get_scan_results(self) -> List[ScanResult]:
        """Get current scan results"""
        pass

    @abstractmethod
    async def transmit(self, frequency: float, data: bytes, **kwargs) -> bool:
        """Transmit data on specified frequency"""
        pass

    @abstractmethod
    async def receive(self, frequency: float, timeout: float = 5.0) -> Optional[SignalData]:
        """Receive data on specified frequency"""
        pass

    def get_status(self) -> DeviceStatus:
        """Get current device status"""
        return self.status

    def is_connected(self) -> bool:
        """Check if device is connected"""
        return self.status in [DeviceStatus.CONNECTED, DeviceStatus.IDLE, DeviceStatus.BUSY]

    async def health_check(self) -> bool:
        """Perform health check on device"""
        try:
            if not self.is_connected():
                return False
            # Subclasses can override for more specific checks
            return True
        except Exception as e:
            logger.error(f"Health check failed for {self.device_id}: {e}")
            return False

    def to_device_info(self) -> DeviceInfo:
        """Convert to DeviceInfo model"""
        return DeviceInfo(
            device_id=self.device_id,
            device_type=self.device_type,
            name=self.name,
            status=self.status,
            serial_number=self.serial_number,
            firmware_version=self.firmware_version,
            capabilities=self.capabilities,
            metadata=self.metadata,
            last_seen=self.last_seen,
        )
