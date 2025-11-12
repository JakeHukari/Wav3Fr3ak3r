from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from enum import Enum
from datetime import datetime


class DeviceType(str, Enum):
    """Supported device types"""
    WIFI_PINEAPPLE = "wifi_pineapple"
    YARD_STICK_ONE = "yard_stick_one"
    CRAZY_RADIO = "crazy_radio"
    CRAZY_RADIO_PA = "crazy_radio_pa"


class DeviceStatus(str, Enum):
    """Device connection status"""
    CONNECTED = "connected"
    DISCONNECTED = "disconnected"
    ERROR = "error"
    BUSY = "busy"
    IDLE = "idle"


class DeviceInfo(BaseModel):
    """Device information model"""
    device_id: str
    device_type: DeviceType
    name: str
    status: DeviceStatus = DeviceStatus.DISCONNECTED
    serial_number: Optional[str] = None
    firmware_version: Optional[str] = None
    capabilities: List[str] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    last_seen: Optional[datetime] = None


class SignalData(BaseModel):
    """Signal data from RF devices"""
    device_id: str
    timestamp: datetime
    frequency: float  # MHz
    signal_strength: Optional[float] = None  # dBm
    bandwidth: Optional[float] = None
    modulation: Optional[str] = None
    data: Optional[bytes] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class DeviceCommand(BaseModel):
    """Command to send to a device"""
    device_id: str
    command: str
    parameters: Dict[str, Any] = Field(default_factory=dict)


class DeviceResponse(BaseModel):
    """Response from device command"""
    device_id: str
    command: str
    success: bool
    data: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)


class ScanConfig(BaseModel):
    """Configuration for frequency scanning"""
    device_id: str
    start_freq: float  # MHz
    end_freq: float  # MHz
    step: float = 0.1  # MHz
    dwell_time: float = 0.1  # seconds
    bandwidth: Optional[float] = None


class ScanResult(BaseModel):
    """Result from frequency scan"""
    device_id: str
    frequency: float
    signal_strength: float
    timestamp: datetime
    metadata: Dict[str, Any] = Field(default_factory=dict)
