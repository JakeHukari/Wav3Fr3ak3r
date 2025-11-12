import asyncio
from typing import Optional, Dict, Any, List
from datetime import datetime
from loguru import logger

from .base import BaseDevice
from app.models import DeviceType, DeviceStatus, DeviceInfo, SignalData, ScanConfig, ScanResult


class YardStickOne(BaseDevice):
    """Yard Stick One sub-1GHz transceiver controller"""

    def __init__(self, device_id: str, serial_port: Optional[str] = None):
        super().__init__(device_id, DeviceType.YARD_STICK_ONE, "Yard Stick One")
        self.serial_port = serial_port
        self.capabilities = [
            "sub1ghz_tx",
            "sub1ghz_rx",
            "frequency_scan",
            "signal_analysis",
            "packet_sniffing",
            "replay_attacks",
        ]
        self._rfcat = None
        self._scanning = False
        self._scan_task = None
        self._scan_results = []

        # Frequency ranges (in MHz)
        self.frequency_ranges = [
            (300, 348),
            (391, 464),
            (782, 928),
        ]

    async def connect(self) -> bool:
        """Connect to Yard Stick One via RfCat"""
        try:
            # Import RfCat in runtime to avoid import errors if not installed
            import rflib

            # Run in executor to avoid blocking
            loop = asyncio.get_event_loop()
            self._rfcat = await loop.run_in_executor(
                None,
                lambda: rflib.RfCat(self.serial_port) if self.serial_port else rflib.RfCat()
            )

            # Get device information
            self.firmware_version = await loop.run_in_executor(None, self._rfcat.getPartNum)
            self.serial_number = self.serial_port or "AUTO"

            self.status = DeviceStatus.CONNECTED
            self.last_seen = datetime.now()
            logger.info(f"Connected to Yard Stick One: {self.device_id}")
            return True

        except ImportError:
            logger.error("RfCat library not installed. Run: pip install rfcat")
            self.status = DeviceStatus.ERROR
            return False
        except Exception as e:
            logger.error(f"Error connecting to Yard Stick One {self.device_id}: {e}")
            self.status = DeviceStatus.ERROR
            return False

    async def disconnect(self) -> bool:
        """Disconnect from Yard Stick One"""
        try:
            if self._scanning:
                await self.stop_scan()

            if self._rfcat:
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, self._rfcat.cleanup)
                self._rfcat = None

            self.status = DeviceStatus.DISCONNECTED
            logger.info(f"Disconnected from Yard Stick One: {self.device_id}")
            return True
        except Exception as e:
            logger.error(f"Error disconnecting from Yard Stick One {self.device_id}: {e}")
            return False

    async def get_info(self) -> DeviceInfo:
        """Get Yard Stick One device information"""
        return self.to_device_info()

    async def send_command(self, command: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Send command to Yard Stick One"""
        if not self._rfcat:
            raise RuntimeError("Device not connected")

        try:
            self.status = DeviceStatus.BUSY
            loop = asyncio.get_event_loop()

            result = {}

            if command == "set_frequency":
                freq = parameters.get("frequency")
                await loop.run_in_executor(None, self._rfcat.setFreq, int(freq * 1000000))
                result = {"success": True, "frequency": freq}

            elif command == "set_modulation":
                mod = parameters.get("modulation", "ASK_OOK")
                mod_map = {
                    "ASK_OOK": 0,
                    "FSK2": 1,
                    "GFSK": 2,
                    "MSK": 3,
                }
                await loop.run_in_executor(None, self._rfcat.setMdmModulation, mod_map.get(mod, 0))
                result = {"success": True, "modulation": mod}

            elif command == "set_power":
                power = parameters.get("power", 0)
                await loop.run_in_executor(None, self._rfcat.setMaxPower)
                result = {"success": True, "power": power}

            else:
                result = {"success": False, "error": f"Unknown command: {command}"}

            self.status = DeviceStatus.IDLE
            self.last_seen = datetime.now()
            return result

        except Exception as e:
            logger.error(f"Error sending command to Yard Stick One: {e}")
            self.status = DeviceStatus.ERROR
            raise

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
        loop = asyncio.get_event_loop()

        while self._scanning:
            current_freq = config.start_freq

            while current_freq <= config.end_freq and self._scanning:
                try:
                    # Set frequency
                    await loop.run_in_executor(
                        None,
                        self._rfcat.setFreq,
                        int(current_freq * 1000000)
                    )

                    # Measure RSSI
                    rssi = await loop.run_in_executor(None, self._rfcat.getRSSI)

                    # Store result if signal detected
                    if rssi > -100:  # Threshold
                        self._scan_results.append(ScanResult(
                            device_id=self.device_id,
                            frequency=current_freq,
                            signal_strength=float(rssi),
                            timestamp=datetime.now(),
                        ))

                    # Dwell time
                    await asyncio.sleep(config.dwell_time)

                    current_freq += config.step

                except Exception as e:
                    logger.error(f"Error during scan: {e}")
                    break

    async def get_scan_results(self) -> List[ScanResult]:
        """Get current scan results"""
        return self._scan_results.copy()

    async def transmit(self, frequency: float, data: bytes, **kwargs) -> bool:
        """Transmit data on specified frequency"""
        if not self._rfcat:
            return False

        try:
            loop = asyncio.get_event_loop()

            # Set frequency
            await loop.run_in_executor(
                None,
                self._rfcat.setFreq,
                int(frequency * 1000000)
            )

            # Set modulation if specified
            if "modulation" in kwargs:
                await self.send_command("set_modulation", {"modulation": kwargs["modulation"]})

            # Transmit data
            await loop.run_in_executor(None, self._rfcat.RFxmit, data)

            self.last_seen = datetime.now()
            return True

        except Exception as e:
            logger.error(f"Error transmitting: {e}")
            return False

    async def receive(self, frequency: float, timeout: float = 5.0) -> Optional[SignalData]:
        """Receive data on specified frequency"""
        if not self._rfcat:
            return None

        try:
            loop = asyncio.get_event_loop()

            # Set frequency
            await loop.run_in_executor(
                None,
                self._rfcat.setFreq,
                int(frequency * 1000000)
            )

            # Put in RX mode
            await loop.run_in_executor(None, self._rfcat.setModeRX)

            # Wait for data with timeout
            data = await asyncio.wait_for(
                loop.run_in_executor(None, self._rfcat.RFrecv),
                timeout=timeout
            )

            if data:
                return SignalData(
                    device_id=self.device_id,
                    timestamp=datetime.now(),
                    frequency=frequency,
                    signal_strength=float(await loop.run_in_executor(None, self._rfcat.getRSSI)),
                    data=data,
                )

            return None

        except asyncio.TimeoutError:
            return None
        except Exception as e:
            logger.error(f"Error receiving: {e}")
            return None
