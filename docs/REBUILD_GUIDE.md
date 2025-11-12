# Wav3Fr3ak3r Rebuild Guide

**Complete guide for rebuilding this project optimally for your specific hardware setup**

---

## Table of Contents
1. [System Overview](#system-overview)
2. [Your Hardware Configuration](#your-hardware-configuration)
3. [Architecture Decision](#architecture-decision)
4. [Prerequisites](#prerequisites)
5. [Phase 1: Environment Setup](#phase-1-environment-setup)
6. [Phase 2: USB Device Configuration](#phase-2-usb-device-configuration)
7. [Phase 3: Backend Implementation](#phase-3-backend-implementation)
8. [Phase 4: Frontend Implementation](#phase-4-frontend-implementation)
9. [Phase 5: Integration & Testing](#phase-5-integration--testing)
10. [Troubleshooting](#troubleshooting)

---

## System Overview

### What We're Building
A unified web-based dashboard for controlling multiple RF security testing devices:
- Real-time device monitoring and control
- Concurrent multi-device operation
- Frequency scanning and visualization
- Signal capture and analysis
- Export capabilities for scan results

### Tech Stack
- **Backend**: Python FastAPI (WSL/Linux)
- **Frontend**: React + TypeScript + Vite (Windows)
- **Communication**: REST API + WebSocket
- **USB Access**: usbipd-win for WSL device passthrough
- **Visualization**: Recharts for signal graphs

---

## Your Hardware Configuration

### Identified Devices

#### 1. WiFi Pineapple Mk7
- **BUSID**: 2-2
- **VID:PID**: 0b95:772b
- **Connection**: USB Ethernet adapter (network-based API)
- **Default IP**: 172.16.42.1
- **Communication**: HTTP REST API
- **Driver Status**: ✅ Windows native support

#### 2. Crazy Radio PA
- **BUSID**: 6-2
- **VID:PID**: 1915:0102 (bootloader) → 1915:7777 (runtime)
- **Connection**: USB direct
- **Frequency Range**: 2400-2525 MHz
- **Communication**: PyUSB (libusb)
- **Driver Status**: ⚠️ Requires WinUSB/libusb driver OR Linux

#### 3. Yard Stick One
- **BUSID**: 5-3
- **VID:PID**: 0000:0006 (enumeration issue on Windows)
- **Connection**: USB serial
- **Frequency Ranges**: 300-348 MHz, 391-464 MHz, 782-928 MHz
- **Communication**: RfCat (Linux-focused library)
- **Driver Status**: ❌ Requires Linux drivers (rfcat)

---

## Architecture Decision

### ✅ RECOMMENDED: WSL Backend + Windows Frontend

**Why This Architecture:**

1. **USB Device Access**
   - Yard Stick One requires RfCat (Linux-only)
   - Crazy Radio PA works best with native Linux libusb
   - WiFi Pineapple works anywhere (network-based)

2. **Development Experience**
   - Frontend dev in Windows (native VS Code, browser dev tools)
   - Backend in WSL (native Python USB libraries)
   - Best of both worlds

3. **USB Passthrough**
   - usbipd-win handles device passthrough seamlessly
   - Devices auto-reattach on WSL restart
   - Clean separation of concerns

**Architecture Diagram:**
```
┌─────────────────────────────────────────────────┐
│  Windows Host                                   │
│                                                 │
│  ┌───────────────────────────────────────────┐ │
│  │  Frontend (React + TypeScript)            │ │
│  │  - Vite Dev Server (port 5173)            │ │
│  │  - Browser-based UI                       │ │
│  │  - WebSocket client                       │ │
│  └─────────────┬─────────────────────────────┘ │
│                │                                 │
│                │ HTTP/WS (localhost:8000)        │
│                │                                 │
│  ┌─────────────▼─────────────────────────────┐ │
│  │  WSL (Ubuntu)                             │ │
│  │                                           │ │
│  │  Backend (Python FastAPI)                │ │
│  │  - API Server (port 8000)                │ │
│  │  - WebSocket Server                      │ │
│  │  - Device Manager                        │ │
│  │                                           │ │
│  │  USB Device Drivers:                     │ │
│  │  ├─ RfCat (Yard Stick One)              │ │
│  │  ├─ PyUSB (Crazy Radio PA)              │ │
│  │  └─ HTTP Client (WiFi Pineapple)        │ │
│  │     │         │            │             │ │
│  └─────┼─────────┼────────────┼─────────────┘ │
│        │         │            │                 │
│        │   usbipd passthrough │                 │
│        │         │            │                 │
│  ┌─────▼─────────▼────────────▼─────────────┐ │
│  │  USB Devices (Physical Hardware)         │ │
│  │  - Yard Stick One (BUSID 5-3)            │ │
│  │  - Crazy Radio PA (BUSID 6-2)            │ │
│  │  - WiFi Pineapple (BUSID 2-2, network)   │ │
│  └───────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

---

## Prerequisites

### Windows Requirements
- Windows 10/11 (version 2004 or higher)
- WSL2 installed and configured
- usbipd-win installed
- PowerShell 7+ (recommended)
- Administrator access for USB operations

### WSL Requirements
- Ubuntu 22.04 LTS (recommended) or similar distro
- Python 3.9 or higher
- USB device access configured
- Network access to Windows host

### Software to Install

#### On Windows:
```powershell
# Install WSL2 (if not already installed)
wsl --install

# Install usbipd-win
winget install --interactive --exact dorssel.usbipd-win

# Install Node.js 18+ LTS
winget install OpenJS.NodeJS.LTS
```

#### On WSL (Ubuntu):
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and development tools
sudo apt install -y python3 python3-pip python3-venv

# Install USB tools
sudo apt install -y libusb-1.0-0-dev libudev-dev

# Install RfCat dependencies
sudo apt install -y python3-usb python3-pyqt5

# Install usbip tools
sudo apt install -y linux-tools-generic hwdata
sudo update-alternatives --install /usr/local/bin/usbip usbip /usr/lib/linux-tools/*-generic/usbip 20
```

---

## Phase 1: Environment Setup

### Step 1.1: Configure WSL Networking

Create/edit `/etc/wsl.conf` in WSL:
```bash
sudo nano /etc/wsl.conf
```

Add:
```ini
[boot]
systemd=true

[network]
generateResolvConf=true

[interop]
enabled=true
appendWindowsPath=true
```

Restart WSL:
```powershell
# In PowerShell
wsl --shutdown
wsl
```

### Step 1.2: Configure USB Access in WSL

Add your user to dialout group:
```bash
sudo usermod -a -G dialout $USER
sudo usermod -a -G plugdev $USER
```

Create udev rules for USB devices:
```bash
sudo nano /etc/udev/rules.d/99-rf-devices.rules
```

Add:
```
# Yard Stick One / RfCat
SUBSYSTEM=="usb", ATTRS{idVendor}=="1d50", ATTRS{idProduct}=="6098", MODE="0666", GROUP="plugdev"

# Crazy Radio PA (bootloader)
SUBSYSTEM=="usb", ATTRS{idVendor}=="1915", ATTRS{idProduct}=="0102", MODE="0666", GROUP="plugdev"

# Crazy Radio PA (runtime)
SUBSYSTEM=="usb", ATTRS{idVendor}=="1915", ATTRS{idProduct}=="7777", MODE="0666", GROUP="plugdev"

# WiFi Pineapple (ASIX Ethernet)
SUBSYSTEM=="usb", ATTRS{idVendor}=="0b95", ATTRS{idProduct}=="772b", MODE="0666", GROUP="plugdev"
```

Reload udev rules:
```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

### Step 1.3: Test WSL Connectivity

Verify WSL can reach Windows:
```bash
# Get Windows host IP
cat /etc/resolv.conf | grep nameserver | awk '{print $2}'

# Test connectivity
ping -c 2 $(cat /etc/resolv.conf | grep nameserver | awk '{print $2}')
```

---

## Phase 2: USB Device Configuration

### Step 2.1: Bind Devices in Windows

Open PowerShell as Administrator:
```powershell
# List all USB devices
usbipd list

# Bind RF devices (makes them shareable)
usbipd bind --busid 2-2  # WiFi Pineapple
usbipd bind --busid 6-2  # Crazy Radio PA
usbipd bind --busid 5-3  # Yard Stick One
```

### Step 2.2: Attach Devices to WSL

Still in PowerShell (Admin):
```powershell
# Attach devices to WSL
usbipd attach --wsl --busid 2-2
usbipd attach --wsl --busid 6-2
usbipd attach --wsl --busid 5-3

# Verify attachment
usbipd list
# Should show "Attached" status
```

### Step 2.3: Verify in WSL

In WSL terminal:
```bash
# List USB devices
lsusb

# Expected output should include:
# - Bus XXX Device XXX: ID 0b95:772b ASIX Electronics Corp. AX88772B
# - Bus XXX Device XXX: ID 1915:0102 Nordic Semiconductor ASA
# - Bus XXX Device XXX: ID 1d50:6098 (Yard Stick One when properly detected)

# Check device permissions
ls -la /dev/ttyUSB* 2>/dev/null || echo "No serial devices found yet"
```

### Step 2.4: Fix Crazy Radio PA Bootloader Issue

If Crazy Radio shows VID:PID 1915:0102 (bootloader mode):

```bash
# Install crazyradio-firmware tools
git clone https://github.com/bitcraze/crazyradio-firmware.git
cd crazyradio-firmware

# Follow firmware flashing instructions
# This will switch device from bootloader (0102) to runtime (7777)
```

### Step 2.5: Auto-Attach on WSL Restart (Optional)

Create PowerShell script: `C:\Users\Jake\Desktop\attach-rf-devices.ps1`
```powershell
# Attach RF devices to WSL
usbipd attach --wsl --busid 2-2
usbipd attach --wsl --busid 6-2
usbipd attach --wsl --busid 5-3

Write-Host "RF devices attached to WSL" -ForegroundColor Green
```

Run on startup or manually when needed.

---

## Phase 3: Backend Implementation

### Step 3.1: Project Structure

Create in WSL:
```bash
cd /mnt/c/Users/Jake/Desktop/Wav3Fr3ak3r

mkdir -p backend/{app/{api,core,devices,models},tests}
```

**Directory Structure:**
```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                    # FastAPI application entry
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes.py             # API route definitions
│   │   ├── devices.py            # Device endpoints
│   │   └── websocket.py          # WebSocket handler
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py             # Settings & configuration
│   │   └── events.py             # Startup/shutdown events
│   ├── devices/
│   │   ├── __init__.py
│   │   ├── base.py               # BaseDevice abstract class
│   │   ├── manager.py            # Device manager singleton
│   │   ├── wifi_pineapple.py    # Pineapple implementation
│   │   ├── crazy_radio.py       # Crazy Radio implementation
│   │   └── yard_stick.py        # Yard Stick implementation
│   └── models/
│       ├── __init__.py
│       ├── device.py             # Device data models
│       ├── scan.py               # Scan configuration models
│       └── response.py           # API response models
├── requirements.txt               # Python dependencies
├── .env.example                  # Environment variables template
└── README.md                     # Backend documentation
```

### Step 3.2: Dependencies

Create `requirements.txt`:
```txt
# Web Framework
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6
websockets==12.0

# Configuration & Validation
pydantic==2.5.0
pydantic-settings==2.1.0
python-dotenv==1.0.0

# HTTP Client (for WiFi Pineapple)
httpx==0.25.2
aiohttp==3.9.1

# USB Device Access
pyusb==1.2.1
pyserial==3.5

# RfCat (Yard Stick One)
# Note: Install after setup, may need manual installation
# rfcat

# Logging
loguru==0.7.2

# CORS
python-cors==1.0.0

# Testing
pytest==7.4.3
pytest-asyncio==0.21.1
```

### Step 3.3: Core Configuration

**File: `backend/app/core/config.py`**
```python
from pydantic_settings import BaseSettings
from typing import List, Optional


class Settings(BaseSettings):
    """Application configuration"""

    # API Settings
    PROJECT_NAME: str = "Wav3Fr3ak3r"
    VERSION: str = "2.0.0"
    DESCRIPTION: str = "Unified RF Security Testing Platform"
    API_V1_PREFIX: str = "/api/v1"

    # Server Settings
    HOST: str = "0.0.0.0"  # Bind to all interfaces for WSL
    PORT: int = 8000
    RELOAD: bool = True

    # CORS Settings - Allow Windows host
    CORS_ORIGINS: List[str] = [
        "http://localhost:5173",  # Vite dev server
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # Device Settings
    WIFI_PINEAPPLE_DEFAULT_IP: str = "172.16.42.1"
    WIFI_PINEAPPLE_API_KEY: Optional[str] = None

    # USB Device VID:PID
    CRAZY_RADIO_VID: int = 0x1915
    CRAZY_RADIO_PID_BOOT: int = 0x0102  # Bootloader mode
    CRAZY_RADIO_PID_RUN: int = 0x7777   # Runtime mode

    YARD_STICK_VID: int = 0x1d50
    YARD_STICK_PID: int = 0x6098

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "wav3fr3ak3r.log"

    # Scanning
    MAX_SCAN_RESULTS: int = 10000
    SCAN_RESULT_TTL: int = 3600  # seconds

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
```

### Step 3.4: Device Base Class

**File: `backend/app/devices/base.py`**
```python
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum


class DeviceType(str, Enum):
    WIFI_PINEAPPLE = "wifi_pineapple"
    YARD_STICK_ONE = "yard_stick_one"
    CRAZY_RADIO = "crazy_radio"
    CRAZY_RADIO_PA = "crazy_radio_pa"


class DeviceStatus(str, Enum):
    DISCONNECTED = "disconnected"
    CONNECTED = "connected"
    IDLE = "idle"
    BUSY = "busy"
    ERROR = "error"


class BaseDevice(ABC):
    """Abstract base class for all RF devices"""

    def __init__(self, device_id: str, device_type: DeviceType, name: str):
        self.device_id = device_id
        self.device_type = device_type
        self.name = name
        self.status = DeviceStatus.DISCONNECTED
        self.capabilities: List[str] = []
        self.firmware_version: Optional[str] = None
        self.serial_number: Optional[str] = None
        self.last_seen: Optional[datetime] = None
        self.metadata: Dict[str, Any] = {}

    @abstractmethod
    async def connect(self) -> bool:
        """Connect to the device"""
        pass

    @abstractmethod
    async def disconnect(self) -> bool:
        """Disconnect from the device"""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Perform health check on device"""
        pass

    def is_connected(self) -> bool:
        """Check if device is connected"""
        return self.status in [
            DeviceStatus.CONNECTED,
            DeviceStatus.IDLE,
            DeviceStatus.BUSY
        ]

    def to_dict(self) -> Dict[str, Any]:
        """Convert device to dictionary"""
        return {
            "device_id": self.device_id,
            "device_type": self.device_type.value,
            "name": self.name,
            "status": self.status.value,
            "capabilities": self.capabilities,
            "firmware_version": self.firmware_version,
            "serial_number": self.serial_number,
            "last_seen": self.last_seen.isoformat() if self.last_seen else None,
            "metadata": self.metadata
        }
```

*Continue in next documentation file...*

---

**Next Steps:**
- Detailed device implementations (WiFi Pineapple, Crazy Radio, Yard Stick)
- FastAPI route definitions
- WebSocket implementation
- Frontend architecture and implementation
- Testing procedures

See additional documentation files for complete implementation details.
