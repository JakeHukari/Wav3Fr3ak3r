import httpx
from typing import Optional, Dict, Any, List
from datetime import datetime
from loguru import logger

from .base import BaseDevice
from app.models import DeviceType, DeviceStatus, DeviceInfo, SignalData, ScanConfig, ScanResult


class WiFiPineapple(BaseDevice):
    """WiFi Pineapple Mk7 device controller"""

    def __init__(self, device_id: str, host: str, api_key: Optional[str] = None):
        super().__init__(device_id, DeviceType.WIFI_PINEAPPLE, "WiFi Pineapple Mk7")
        self.host = host
        self.api_key = api_key
        self.base_url = f"http://{host}"
        self.capabilities = [
            "wifi_scanning",
            "ap_creation",
            "deauth_attacks",
            "client_monitoring",
            "packet_capture",
            "dns_spoofing",
        ]
        self._client: Optional[httpx.AsyncClient] = None
        self._scanning = False

    async def connect(self) -> bool:
        """Connect to WiFi Pineapple API"""
        try:
            headers = {}
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"

            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                headers=headers,
                timeout=10.0
            )

            # Test connection with API info endpoint
            response = await self._client.get("/api/info")

            if response.status_code == 200:
                data = response.json()
                self.status = DeviceStatus.CONNECTED
                self.firmware_version = data.get("firmware_version")
                self.serial_number = data.get("serial_number")
                self.last_seen = datetime.now()
                logger.info(f"Connected to WiFi Pineapple: {self.device_id}")
                return True
            else:
                logger.error(f"Failed to connect to WiFi Pineapple: HTTP {response.status_code}")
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

    async def get_info(self) -> DeviceInfo:
        """Get WiFi Pineapple device information"""
        return self.to_device_info()

    async def send_command(self, command: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Send command to WiFi Pineapple API"""
        if not self._client:
            raise RuntimeError("Device not connected")

        try:
            self.status = DeviceStatus.BUSY

            # Map commands to API endpoints
            endpoint_map = {
                "start_ap": "/api/ap/start",
                "stop_ap": "/api/ap/stop",
                "scan_networks": "/api/scan/start",
                "get_clients": "/api/clients",
                "start_deauth": "/api/deauth/start",
                "stop_deauth": "/api/deauth/stop",
            }

            endpoint = endpoint_map.get(command)
            if not endpoint:
                raise ValueError(f"Unknown command: {command}")

            response = await self._client.post(endpoint, json=parameters)
            result = response.json()

            self.status = DeviceStatus.IDLE
            self.last_seen = datetime.now()

            return result

        except Exception as e:
            logger.error(f"Error sending command to WiFi Pineapple: {e}")
            self.status = DeviceStatus.ERROR
            raise

    async def start_scan(self, config: ScanConfig) -> bool:
        """Start WiFi network scanning"""
        try:
            result = await self.send_command("scan_networks", {
                "duration": config.dwell_time,
            })
            self._scanning = True
            return result.get("success", False)
        except Exception as e:
            logger.error(f"Error starting WiFi scan: {e}")
            return False

    async def stop_scan(self) -> bool:
        """Stop WiFi scanning"""
        self._scanning = False
        return True

    async def get_scan_results(self) -> List[ScanResult]:
        """Get WiFi scan results"""
        if not self._client:
            return []

        try:
            response = await self._client.get("/api/scan/results")
            data = response.json()

            results = []
            for ap in data.get("access_points", []):
                results.append(ScanResult(
                    device_id=self.device_id,
                    frequency=self._channel_to_freq(ap.get("channel", 1)),
                    signal_strength=float(ap.get("signal", -100)),
                    timestamp=datetime.now(),
                    metadata={
                        "ssid": ap.get("ssid"),
                        "bssid": ap.get("bssid"),
                        "encryption": ap.get("encryption"),
                        "channel": ap.get("channel"),
                    }
                ))

            return results

        except Exception as e:
            logger.error(f"Error getting WiFi scan results: {e}")
            return []

    async def transmit(self, frequency: float, data: bytes, **kwargs) -> bool:
        """Transmit data (creates fake AP for WiFi)"""
        ssid = kwargs.get("ssid", "TestAP")
        try:
            result = await self.send_command("start_ap", {
                "ssid": ssid,
                "channel": self._freq_to_channel(frequency),
            })
            return result.get("success", False)
        except Exception as e:
            logger.error(f"Error creating AP: {e}")
            return False

    async def receive(self, frequency: float, timeout: float = 5.0) -> Optional[SignalData]:
        """Receive WiFi data on specified channel"""
        # Start monitoring on specific channel
        channel = self._freq_to_channel(frequency)
        # This would require packet capture implementation
        return None

    def _channel_to_freq(self, channel: int) -> float:
        """Convert WiFi channel to frequency"""
        if channel <= 13:
            return 2407 + (channel * 5)
        elif channel == 14:
            return 2484
        else:
            return 5000 + (channel * 5)

    def _freq_to_channel(self, frequency: float) -> int:
        """Convert frequency to WiFi channel"""
        if 2400 <= frequency <= 2500:
            if frequency == 2484:
                return 14
            return int((frequency - 2407) / 5)
        elif frequency >= 5000:
            return int((frequency - 5000) / 5)
        return 1
