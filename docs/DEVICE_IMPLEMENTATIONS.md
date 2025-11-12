# Device Implementation Guide

Complete implementation details for all supported RF devices.

---

## WiFi Pineapple Mk7 Implementation

### Overview
- **Connection**: Network HTTP API
- **BUSID**: 2-2
- **VID:PID**: 0b95:772b (ASIX Ethernet adapter)
- **Default IP**: 172.16.42.1
- **Authentication**: API key (optional)

### Implementation

**File: `backend/app/devices/wifi_pineapple.py`**

```python
import httpx
from typing import Dict, Any, Optional
from datetime import datetime
from loguru import logger

from .base import BaseDevice, DeviceType, DeviceStatus


class WiFiPineapple(BaseDevice):
    """WiFi Pineapple Mk7 controller"""

    def __init__(
        self,
        device_id: str,
        host: str,
        api_key: Optional[str] = None,
        port: int = 1471
    ):
        super().__init__(device_id, DeviceType.WIFI_PINEAPPLE, "WiFi Pineapple Mk7")
        self.host = host
        self.api_key = api_key
        self.port = port
        self.base_url = f"http://{host}:{port}/api"
        self.capabilities = [
            "wifi_ap",
            "wifi_monitor",
            "packet_capture",
            "deauth",
            "evil_twin",
            "client_enumeration"
        ]
        self._client: Optional[httpx.AsyncClient] = None

    async def connect(self) -> bool:
        """Connect to WiFi Pineapple via HTTP API"""
        try:
            # Create HTTP client
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=headers,
                timeout=10.0
            )

            # Test connection with system info request
            response = await self._client.get("/system/info")
            response.raise_for_status()

            data = response.json()
            self.firmware_version = data.get("version", "unknown")
            self.serial_number = data.get("serial", "unknown")

            self.status = DeviceStatus.CONNECTED
            self.last_seen = datetime.now()
            logger.info(f"Connected to WiFi Pineapple: {self.device_id}")
            return True

        except httpx.HTTPError as e:
            logger.error(f"HTTP error connecting to WiFi Pineapple {self.device_id}: {e}")
            self.status = DeviceStatus.ERROR
            return False
        except Exception as e:
            logger.error(f"Error connecting to WiFi Pineapple {self.device_id}: {e}")
            self.status = DeviceStatus.ERROR
            return False

    async def disconnect(self) -> bool:
        """Disconnect from WiFi Pineapple"""
        try:
            if self._client:
                await self._client.aclose()
                self._client = None

            self.status = DeviceStatus.DISCONNECTED
            logger.info(f"Disconnected from WiFi Pineapple: {self.device_id}")
            return True

        except Exception as e:
            logger.error(f"Error disconnecting from WiFi Pineapple {self.device_id}: {e}")
            return False

    async def health_check(self) -> bool:
        """Check if Pineapple is responding"""
        if not self._client:
            return False

        try:
            response = await self._client.get("/system/info")
            response.raise_for_status()
            self.last_seen = datetime.now()
            return True
        except Exception as e:
            logger.error(f"Health check failed for {self.device_id}: {e}")
            return False

    async def scan_networks(self) -> list:
        """Scan for WiFi networks"""
        if not self.is_connected():
            raise Exception("Device not connected")

        try:
            response = await self._client.post("/scan/start")
            response.raise_for_status()

            # Poll for results
            scan_id = response.json().get("scan_id")
            # Wait for scan to complete
            await asyncio.sleep(5)

            results_response = await self._client.get(f"/scan/results/{scan_id}")
            results_response.raise_for_status()

            return results_response.json().get("networks", [])

        except Exception as e:
            logger.error(f"Error scanning networks: {e}")
            raise
```

### Testing WiFi Pineapple Connection

```bash
# In WSL terminal
cd /mnt/c/Users/Jake/Desktop/Wav3Fr3ak3r/backend

# Test network connectivity to Pineapple
ping -c 2 172.16.42.1

# Test API endpoint
curl http://172.16.42.1:1471/api/system/info
```

---

## Crazy Radio PA Implementation

### Overview
- **Connection**: USB direct via PyUSB
- **BUSID**: 6-2
- **VID:PID**: 1915:0102 (bootloader) → 1915:7777 (runtime)
- **Frequency Range**: 2400-2525 MHz
- **Power**: Enhanced with PA (power amplifier)

### Critical: Firmware Mode

The device must be in **runtime mode** (1915:7777), not bootloader mode (1915:0102).

**Check current mode:**
```bash
lsusb | grep 1915
```

**If showing 0102 (bootloader), flash firmware:**
```bash
# Install firmware tools
git clone https://github.com/bitcraze/crazyradio-firmware.git
cd crazyradio-firmware

# Follow flashing instructions to switch to runtime mode
```

### Implementation

**File: `backend/app/devices/crazy_radio.py`**

```python
import usb.core
import usb.util
import asyncio
from typing import Optional, List
from datetime import datetime
from loguru import logger

from .base import BaseDevice, DeviceType, DeviceStatus
from app.core.config import settings


class CrazyRadioPA(BaseDevice):
    """Crazy Radio PA 2.4GHz transceiver"""

    # USB IDs
    VENDOR_ID = settings.CRAZY_RADIO_VID  # 0x1915
    PRODUCT_ID = settings.CRAZY_RADIO_PID_RUN  # 0x7777 (runtime mode)

    # Frequency range
    FREQ_MIN = 2400.0  # MHz
    FREQ_MAX = 2525.0  # MHz

    # Radio channels
    CHANNELS = 125  # 2400-2525 MHz in 1 MHz steps

    def __init__(self, device_id: str):
        super().__init__(device_id, DeviceType.CRAZY_RADIO_PA, "Crazy Radio PA")
        self.capabilities = [
            "2.4ghz_tx",
            "2.4ghz_rx",
            "frequency_scan",
            "packet_sniffing",
            "enhanced_power"
        ]
        self._usb_device = None
        self._scanning = False
        self._scan_results = []

    async def connect(self) -> bool:
        """Connect to Crazy Radio via USB"""
        try:
            loop = asyncio.get_event_loop()

            # Find USB device in runtime mode
            self._usb_device = await loop.run_in_executor(
                None,
                lambda: usb.core.find(
                    idVendor=self.VENDOR_ID,
                    idProduct=self.PRODUCT_ID
                )
            )

            if self._usb_device is None:
                # Check if in bootloader mode
                bootloader = await loop.run_in_executor(
                    None,
                    lambda: usb.core.find(
                        idVendor=self.VENDOR_ID,
                        idProduct=settings.CRAZY_RADIO_PID_BOOT
                    )
                )

                if bootloader:
                    logger.error(
                        f"Crazy Radio {self.device_id} in bootloader mode (0102). "
                        "Need to flash runtime firmware."
                    )
                else:
                    logger.error(f"Crazy Radio {self.device_id} not found")

                self.status = DeviceStatus.ERROR
                return False

            # Detach kernel driver if necessary (Linux)
            try:
                if self._usb_device.is_kernel_driver_active(0):
                    await loop.run_in_executor(
                        None,
                        self._usb_device.detach_kernel_driver,
                        0
                    )
            except NotImplementedError:
                # Windows/other platforms may not have kernel drivers
                pass

            # Set configuration
            await loop.run_in_executor(None, self._usb_device.set_configuration)

            # Get device info
            try:
                self.serial_number = await loop.run_in_executor(
                    None,
                    lambda: usb.util.get_string(
                        self._usb_device,
                        self._usb_device.iSerialNumber
                    )
                )
            except:
                self.serial_number = "N/A"

            self.firmware_version = "1.0"  # Query actual version if API available

            self.status = DeviceStatus.CONNECTED
            self.last_seen = datetime.now()
            logger.info(f"Connected to Crazy Radio PA: {self.device_id}")
            return True

        except usb.core.USBError as e:
            logger.error(f"USB error connecting to Crazy Radio {self.device_id}: {e}")
            self.status = DeviceStatus.ERROR
            return False
        except Exception as e:
            logger.error(f"Error connecting to Crazy Radio {self.device_id}: {e}")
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
            logger.info(f"Disconnected from Crazy Radio PA: {self.device_id}")
            return True

        except Exception as e:
            logger.error(f"Error disconnecting from Crazy Radio {self.device_id}: {e}")
            return False

    async def health_check(self) -> bool:
        """Check if device is responsive"""
        if not self._usb_device:
            return False

        try:
            # Attempt a simple USB operation to verify device is present
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(
                None,
                lambda: self._usb_device.ctrl_transfer(0x40, 0x01, 0, 0, [])
            )
            self.last_seen = datetime.now()
            return True
        except Exception as e:
            logger.error(f"Health check failed for {self.device_id}: {e}")
            return False

    async def set_channel(self, channel: int):
        """Set radio channel (0-124)"""
        if not self.is_connected():
            raise Exception("Device not connected")

        if not 0 <= channel < self.CHANNELS:
            raise ValueError(f"Channel must be 0-{self.CHANNELS-1}")

        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self._usb_device.ctrl_transfer(0x40, 0x01, channel, 0, [])
        )

    async def scan_frequencies(self, start_freq: float, end_freq: float, step: float = 1.0):
        """Scan frequency range"""
        if not self.is_connected():
            raise Exception("Device not connected")

        self._scanning = True
        self._scan_results = []

        try:
            freq = start_freq
            while freq <= end_freq and self._scanning:
                # Convert frequency to channel
                channel = int((freq - self.FREQ_MIN) / step)

                if 0 <= channel < self.CHANNELS:
                    await self.set_channel(channel)

                    # Read signal strength (implementation depends on device API)
                    # This is a placeholder
                    signal_strength = -80.0  # dBm

                    self._scan_results.append({
                        "frequency": freq,
                        "signal_strength": signal_strength,
                        "timestamp": datetime.now().isoformat()
                    })

                freq += step
                await asyncio.sleep(0.1)  # Dwell time

        finally:
            self._scanning = False

        return self._scan_results

    async def stop_scan(self):
        """Stop ongoing scan"""
        self._scanning = False
```

### Testing Crazy Radio

```bash
# In WSL terminal
# List USB devices
lsusb | grep 1915

# Expected: Bus XXX Device XXX: ID 1915:7777 (runtime mode)

# Test Python USB access
python3 << EOF
import usb.core
device = usb.core.find(idVendor=0x1915, idProduct=0x7777)
if device:
    print(f"Found Crazy Radio: {device}")
else:
    print("Crazy Radio not found")
EOF
```

---

## Yard Stick One Implementation

### Overview
- **Connection**: USB serial via RfCat
- **BUSID**: 5-3
- **VID:PID**: 1d50:6098 (when properly detected)
- **Frequency Ranges**:
  - 300-348 MHz
  - 391-464 MHz
  - 782-928 MHz

### Critical: Driver Installation

**Install RfCat:**
```bash
# In WSL
cd ~
git clone https://github.com/atlas0fd00m/rfcat.git
cd rfcat
sudo python3 setup.py install

# Test installation
rfcat -h
```

### Implementation

**File: `backend/app/devices/yard_stick.py`**

```python
import asyncio
from typing import Optional, List
from datetime import datetime
from loguru import logger

from .base import BaseDevice, DeviceType, DeviceStatus


class YardStickOne(BaseDevice):
    """Yard Stick One sub-1GHz transceiver"""

    # Frequency ranges in MHz
    FREQ_RANGES = [
        (300, 348),
        (391, 464),
        (782, 928)
    ]

    def __init__(self, device_id: str, serial_port: Optional[str] = None):
        super().__init__(device_id, DeviceType.YARD_STICK_ONE, "Yard Stick One")
        self.serial_port = serial_port
        self.capabilities = [
            "sub1ghz_tx",
            "sub1ghz_rx",
            "frequency_scan",
            "packet_sniffing",
            "replay_attacks"
        ]
        self._rfcat = None
        self._scanning = False
        self._scan_results = []

    async def connect(self) -> bool:
        """Connect to Yard Stick via RfCat"""
        try:
            import rflib

            loop = asyncio.get_event_loop()

            # Connect to RfCat device
            if self.serial_port:
                self._rfcat = await loop.run_in_executor(
                    None,
                    lambda: rflib.RfCat(self.serial_port)
                )
            else:
                # Auto-detect device
                self._rfcat = await loop.run_in_executor(
                    None,
                    rflib.RfCat
                )

            # Get device info
            part_num = await loop.run_in_executor(
                None,
                self._rfcat.getPartNum
            )
            self.firmware_version = f"CC{part_num}"

            self.serial_number = self.serial_port or "AUTO"

            self.status = DeviceStatus.CONNECTED
            self.last_seen = datetime.now()
            logger.info(f"Connected to Yard Stick One: {self.device_id}")
            return True

        except ImportError:
            logger.error("RfCat not installed. Run: sudo python3 setup.py install")
            self.status = DeviceStatus.ERROR
            return False
        except Exception as e:
            logger.error(f"Error connecting to Yard Stick One {self.device_id}: {e}")
            self.status = DeviceStatus.ERROR
            return False

    async def disconnect(self) -> bool:
        """Disconnect from Yard Stick"""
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
            logger.error(f"Error disconnecting from Yard Stick {self.device_id}: {e}")
            return False

    async def health_check(self) -> bool:
        """Check device health"""
        if not self._rfcat:
            return False

        try:
            loop = asyncio.get_event_loop()
            # Ping device
            await loop.run_in_executor(None, self._rfcat.ping)
            self.last_seen = datetime.now()
            return True
        except Exception as e:
            logger.error(f"Health check failed for {self.device_id}: {e}")
            return False

    async def set_frequency(self, freq_mhz: float):
        """Set radio frequency"""
        if not self.is_connected():
            raise Exception("Device not connected")

        # Validate frequency in allowed ranges
        in_range = any(
            start <= freq_mhz <= end
            for start, end in self.FREQ_RANGES
        )

        if not in_range:
            raise ValueError(
                f"Frequency {freq_mhz} MHz not in allowed ranges: {self.FREQ_RANGES}"
            )

        loop = asyncio.get_event_loop()
        freq_hz = int(freq_mhz * 1e6)
        await loop.run_in_executor(None, self._rfcat.setFreq, freq_hz)

    async def scan_frequencies(
        self,
        start_freq: float,
        end_freq: float,
        step: float = 0.1,
        dwell_time: float = 0.1
    ):
        """Scan frequency range"""
        if not self.is_connected():
            raise Exception("Device not connected")

        self._scanning = True
        self._scan_results = []

        try:
            loop = asyncio.get_event_loop()

            # Set to RX mode
            await loop.run_in_executor(None, self._rfcat.setMdmModulation, 2)  # ASK/OOK

            freq = start_freq
            while freq <= end_freq and self._scanning:
                # Set frequency
                await self.set_frequency(freq)

                # Get RSSI (signal strength)
                rssi = await loop.run_in_executor(None, self._rfcat.getRSSI)

                self._scan_results.append({
                    "frequency": freq,
                    "signal_strength": rssi,
                    "timestamp": datetime.now().isoformat()
                })

                freq += step
                await asyncio.sleep(dwell_time)

        finally:
            self._scanning = False

        return self._scan_results

    async def stop_scan(self):
        """Stop ongoing scan"""
        self._scanning = False

    async def transmit(self, data: bytes, freq_mhz: float):
        """Transmit data at specified frequency"""
        if not self.is_connected():
            raise Exception("Device not connected")

        loop = asyncio.get_event_loop()

        # Set frequency
        await self.set_frequency(freq_mhz)

        # Transmit
        await loop.run_in_executor(None, self._rfcat.RFxmit, data)

    async def receive(self, freq_mhz: float, timeout: float = 5.0):
        """Receive data at specified frequency"""
        if not self.is_connected():
            raise Exception("Device not connected")

        loop = asyncio.get_event_loop()

        # Set frequency
        await self.set_frequency(freq_mhz)

        # Receive with timeout
        data, timestamp = await asyncio.wait_for(
            loop.run_in_executor(None, self._rfcat.RFrecv),
            timeout=timeout
        )

        return {
            "data": data.hex(),
            "timestamp": timestamp,
            "frequency": freq_mhz
        }
```

### Testing Yard Stick

```bash
# In WSL terminal
# List serial devices
ls -la /dev/ttyUSB*

# Test RfCat
rfcat -r

# In RfCat shell:
# >>> d.ping()
# >>> d.getPartNum()
# >>> d.setFreq(433920000)  # 433.92 MHz
# >>> d.getRSSI()
```

---

## Device Manager

**File: `backend/app/devices/manager.py`**

```python
from typing import Dict, List, Optional
from loguru import logger
import asyncio

from .base import BaseDevice
from .wifi_pineapple import WiFiPineapple
from .crazy_radio import CrazyRadioPA
from .yard_stick import YardStickOne


class DeviceManager:
    """Singleton manager for all RF devices"""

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
        """Add device to manager"""
        async with self._lock:
            if device.device_id in self.devices:
                logger.warning(f"Device {device.device_id} already exists")
                return False

            self.devices[device.device_id] = device
            logger.info(f"Added device: {device.device_id}")
            return True

    async def remove_device(self, device_id: str) -> bool:
        """Remove device from manager"""
        async with self._lock:
            if device_id not in self.devices:
                return False

            device = self.devices[device_id]

            if device.is_connected():
                await device.disconnect()

            del self.devices[device_id]
            logger.info(f"Removed device: {device_id}")
            return True

    async def get_device(self, device_id: str) -> Optional[BaseDevice]:
        """Get device by ID"""
        return self.devices.get(device_id)

    async def list_devices(self) -> List[Dict]:
        """List all devices"""
        return [device.to_dict() for device in self.devices.values()]

    async def auto_discover(self) -> List[str]:
        """Auto-discover USB devices"""
        discovered = []

        # Try Yard Stick One
        try:
            yard_stick = YardStickOne("yardstick-auto")
            if await yard_stick.connect():
                await self.add_device(yard_stick)
                discovered.append(yard_stick.device_id)
        except Exception as e:
            logger.debug(f"Yard Stick not found: {e}")

        # Try Crazy Radio PA
        try:
            crazy_radio = CrazyRadioPA("crazyradio-pa-auto")
            if await crazy_radio.connect():
                await self.add_device(crazy_radio)
                discovered.append(crazy_radio.device_id)
        except Exception as e:
            logger.debug(f"Crazy Radio PA not found: {e}")

        logger.info(f"Auto-discovered {len(discovered)} devices: {discovered}")
        return discovered


# Global instance
device_manager = DeviceManager()
```

---

**Continue to API documentation...**
