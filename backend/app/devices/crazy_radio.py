import asyncio
import usb.core
import usb.util
from typing import Optional, Dict, Any, List
from datetime import datetime
from loguru import logger

from .base import BaseDevice
from app.models import DeviceType, DeviceStatus, DeviceInfo, SignalData, ScanConfig, ScanResult


class CrazyRadioBase(BaseDevice):
    """Base class for Crazy Radio devices (2.4GHz)"""

    # USB Vendor/Product IDs
    VENDOR_ID = 0x1915
    PRODUCT_ID = 0x7777

    # Radio constants
    FREQ_MIN = 2400.0  # MHz
    FREQ_MAX = 2525.0  # MHz

    def __init__(self, device_id: str, device_type: DeviceType, name: str, enhanced_power: bool = False):
        super().__init__(device_id, device_type, name)
        self.enhanced_power = enhanced_power
        self.capabilities = [
            "2.4ghz_tx",
            "2.4ghz_rx",
            "frequency_scan",
            "packet_sniffing",
            "ack_payloads",
        ]
        self._usb_device = None
        self._scanning = False
        self._scan_task = None
        self._scan_results = []

    async def connect(self) -> bool:
        """Connect to Crazy Radio via USB"""
        try:
            loop = asyncio.get_event_loop()

            # Find USB device
            self._usb_device = await loop.run_in_executor(
                None,
                lambda: usb.core.find(idVendor=self.VENDOR_ID, idProduct=self.PRODUCT_ID)
            )

            if self._usb_device is None:
                logger.error("Crazy Radio not found")
                self.status = DeviceStatus.ERROR
                return False

            # Detach kernel driver if necessary
            if self._usb_device.is_kernel_driver_active(0):
                await loop.run_in_executor(None, self._usb_device.detach_kernel_driver, 0)

            # Set configuration
            await loop.run_in_executor(None, self._usb_device.set_configuration)

            # Get device info
            self.serial_number = await loop.run_in_executor(
                None,
                lambda: usb.util.get_string(self._usb_device, self._usb_device.iSerialNumber)
            )
            self.firmware_version = "1.0"  # Would need to query actual firmware version

            self.status = DeviceStatus.CONNECTED
            self.last_seen = datetime.now()
            logger.info(f"Connected to {self.name}: {self.device_id}")
            return True

        except usb.core.USBError as e:
            logger.error(f"USB error connecting to {self.name}: {e}")
            self.status = DeviceStatus.ERROR
            return False
        except Exception as e:
            logger.error(f"Error connecting to {self.name} {self.device_id}: {e}")
            self.status = DeviceStatus.ERROR
            return False

    async def disconnect(self) -> bool:
        """Disconnect from Crazy Radio"""
        try:
            if self._scanning:
                await self.stop_scan()

            if self._usb_device:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, usb.util.dispose_resources, self._usb_device)
                self._usb_device = None

            self.status = DeviceStatus.DISCONNECTED
            logger.info(f"Disconnected from {self.name}: {self.device_id}")
            return True
        except Exception as e:
            logger.error(f"Error disconnecting from {self.name} {self.device_id}: {e}")
            return False

    async def get_info(self) -> DeviceInfo:
        """Get Crazy Radio device information"""
        return self.to_device_info()

    async def send_command(self, command: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Send command to Crazy Radio"""
        if not self._usb_device:
            raise RuntimeError("Device not connected")

        try:
            self.status = DeviceStatus.BUSY
            result = {}

            if command == "set_frequency":
                freq = parameters.get("frequency")
                if self.FREQ_MIN <= freq <= self.FREQ_MAX:
                    channel = int((freq - 2400) / 1)  # 1MHz channels
                    await self._set_channel(channel)
                    result = {"success": True, "frequency": freq, "channel": channel}
                else:
                    result = {"success": False, "error": "Frequency out of range"}

            elif command == "set_data_rate":
                rate = parameters.get("rate", "2M")  # 250K, 1M, 2M
                await self._set_data_rate(rate)
                result = {"success": True, "data_rate": rate}

            elif command == "set_power":
                power = parameters.get("power", 0)  # 0 = -18dBm, 1 = -12dBm, 2 = -6dBm, 3 = 0dBm
                await self._set_power(power)
                result = {"success": True, "power": power}

            elif command == "set_address":
                address = parameters.get("address")
                await self._set_address(address)
                result = {"success": True, "address": address}

            else:
                result = {"success": False, "error": f"Unknown command: {command}"}

            self.status = DeviceStatus.IDLE
            self.last_seen = datetime.now()
            return result

        except Exception as e:
            logger.error(f"Error sending command to {self.name}: {e}")
            self.status = DeviceStatus.ERROR
            raise

    async def _set_channel(self, channel: int):
        """Set radio channel"""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            self._usb_device.ctrl_transfer,
            0x40,  # bmRequestType
            0x01,  # bRequest (SET_RADIO_CHANNEL)
            channel,
            0,
            None
        )

    async def _set_data_rate(self, rate: str):
        """Set data rate"""
        rate_map = {"250K": 0, "1M": 1, "2M": 2}
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            self._usb_device.ctrl_transfer,
            0x40,
            0x03,  # SET_DATA_RATE
            rate_map.get(rate, 2),
            0,
            None
        )

    async def _set_power(self, power: int):
        """Set transmission power"""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            self._usb_device.ctrl_transfer,
            0x40,
            0x05,  # SET_RADIO_POWER
            power,
            0,
            None
        )

    async def _set_address(self, address: bytes):
        """Set radio address"""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            self._usb_device.ctrl_transfer,
            0x40,
            0x09,  # SET_RADIO_ADDRESS
            0,
            0,
            address
        )

    async def start_scan(self, config: ScanConfig) -> bool:
        """Start frequency scanning"""
        if self._scanning:
            return False

        try:
            self._scanning = True
            self._scan_results = []
            self._scan_task = asyncio.create_task(self._scan_loop(config))
            return True
        except Exception as e:
            logger.error(f"Error starting scan: {e}")
            self._scanning = False
            return False

    async def stop_scan(self) -> bool:
        """Stop frequency scanning"""
        self._scanning = False
        if self._scan_task:
            self._scan_task.cancel()
            try:
                await self._scan_task
            except asyncio.CancelledError:
                pass
            self._scan_task = None
        return True

    async def _scan_loop(self, config: ScanConfig):
        """Background task for frequency scanning"""
        while self._scanning:
            current_freq = config.start_freq

            while current_freq <= config.end_freq and self._scanning:
                try:
                    # Set frequency
                    await self.send_command("set_frequency", {"frequency": current_freq})

                    # Try to receive (carrier detect)
                    data = await self._receive_packet(timeout=config.dwell_time)

                    if data:
                        # Signal detected
                        self._scan_results.append(ScanResult(
                            device_id=self.device_id,
                            frequency=current_freq,
                            signal_strength=-50.0,  # Crazy Radio doesn't provide RSSI
                            timestamp=datetime.now(),
                            metadata={"packet_length": len(data)}
                        ))

                    current_freq += config.step

                except Exception as e:
                    logger.error(f"Error during scan: {e}")
                    break

    async def get_scan_results(self) -> List[ScanResult]:
        """Get current scan results"""
        return self._scan_results.copy()

    async def transmit(self, frequency: float, data: bytes, **kwargs) -> bool:
        """Transmit data on specified frequency"""
        if not self._usb_device:
            return False

        try:
            # Set frequency
            await self.send_command("set_frequency", {"frequency": frequency})

            # Set power if specified
            if "power" in kwargs:
                await self.send_command("set_power", {"power": kwargs["power"]})

            # Transmit packet
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                self._usb_device.write,
                0x01,  # endpoint
                data
            )

            self.last_seen = datetime.now()
            return True

        except Exception as e:
            logger.error(f"Error transmitting: {e}")
            return False

    async def receive(self, frequency: float, timeout: float = 5.0) -> Optional[SignalData]:
        """Receive data on specified frequency"""
        if not self._usb_device:
            return None

        try:
            # Set frequency
            await self.send_command("set_frequency", {"frequency": frequency})

            # Receive packet
            data = await self._receive_packet(timeout)

            if data:
                return SignalData(
                    device_id=self.device_id,
                    timestamp=datetime.now(),
                    frequency=frequency,
                    data=bytes(data),
                )

            return None

        except Exception as e:
            logger.error(f"Error receiving: {e}")
            return None

    async def _receive_packet(self, timeout: float) -> Optional[bytes]:
        """Receive a single packet"""
        try:
            loop = asyncio.get_event_loop()
            data = await asyncio.wait_for(
                loop.run_in_executor(
                    None,
                    self._usb_device.read,
                    0x81,  # endpoint
                    64     # max packet size
                ),
                timeout=timeout
            )
            return bytes(data) if data else None
        except asyncio.TimeoutError:
            return None


class CrazyRadio(CrazyRadioBase):
    """Standard Crazy Radio (2.4GHz, standard power)"""

    def __init__(self, device_id: str):
        super().__init__(device_id, DeviceType.CRAZY_RADIO, "Crazy Radio", enhanced_power=False)


class CrazyRadioPA(CrazyRadioBase):
    """Crazy Radio PA (2.4GHz, power amplifier for extended range)"""

    def __init__(self, device_id: str):
        super().__init__(device_id, DeviceType.CRAZY_RADIO_PA, "Crazy Radio PA", enhanced_power=True)
        self.capabilities.append("extended_range")
