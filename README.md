# Wav3Fr3ak3r 🔊⚡

> **Unified RF Security Testing Platform** - Ultra-powerful, local, WSL-optimized

A comprehensive security testing framework that provides a unified interface for controlling multiple RF devices from a single, intuitive dashboard. Optimized for WSL/Linux environments for maximum performance and compatibility.

## 🎯 Features

- **Multi-Device Control** - Operate WiFi Pineapple, Yard Stick One, and Crazy Radio devices simultaneously
- **Real-Time Visualization** - Live signal strength graphs and frequency spectrum analysis
- **Concurrent Operations** - Scan multiple frequency ranges across different devices
- **WebSocket Updates** - Real-time device status and scan results
- **Auto-Discovery** - Automatic USB device detection and initialization
- **Powerful API** - RESTful API with auto-generated documentation
- **WSL-Optimized** - Native Linux drivers, optimal USB performance

## 📡 Supported Devices

| Device | Frequency Range | Capabilities |
|--------|----------------|--------------|
| **WiFi Pineapple Mk7** | 2.4/5 GHz | WiFi auditing, packet injection, network scanning |
| **Yard Stick One** | 300-928 MHz | Sub-1GHz Tx/Rx, packet sniffing, replay attacks |
| **Crazy Radio PA** | 2400-2525 MHz | 2.4GHz Tx/Rx, extended range, drone communication |

## 🚀 Quick Start (WSL/Linux)

### One-Command Setup

```bash
git clone https://github.com/yourusername/Wav3Fr3ak3r.git
cd Wav3Fr3ak3r
./setup.sh
```

This automated script will:
- ✅ Check and install all dependencies
- ✅ Set up Python virtual environment
- ✅ Install required libraries
- ✅ Check USB device permissions
- ✅ Verify RF device detection
- ✅ Create launcher scripts

### Start the Backend

```bash
./start-backend.sh
```

Access the API at **http://localhost:8000/docs**

### Check Device Status

```bash
./check-devices.sh
```

## 📋 Prerequisites

### System Requirements
- **OS**: WSL2 (Ubuntu 20.04+), Linux, or macOS
- **Python**: 3.9 or higher
- **USB**: libusb-1.0 development libraries

### For WSL Users (Windows)
1. Install WSL2: `wsl --install`
2. Install usbipd-win: `winget install dorssel.usbipd-win`
3. Bind USB devices to WSL:
   ```powershell
   usbipd list
   usbipd bind --busid X-X
   usbipd attach --wsl --busid X-X
   ```

### For Linux Users
```bash
sudo apt update
sudo apt install -y python3 python3-pip python3-venv libusb-1.0-0-dev
sudo usermod -a -G dialout $USER
sudo usermod -a -G plugdev $USER
# Logout and login for group changes to take effect
```

## 📁 Project Structure

```
Wav3Fr3ak3r/
├── setup.sh                 # 🔧 Automated setup script
├── start-backend.sh         # 🚀 Start backend server
├── stop-backend.sh          # 🛑 Stop backend server
├── check-devices.sh         # 🔍 Check USB device status
├── backend/                 # Python FastAPI backend
│   ├── app/
│   │   ├── api/            # REST API routes
│   │   │   ├── devices.py  # Device management endpoints
│   │   │   ├── scan.py     # Frequency scanning endpoints
│   │   │   └── websocket.py # Real-time WebSocket
│   │   ├── devices/        # Device drivers
│   │   │   ├── base.py     # Abstract base device
│   │   │   ├── wifi_pineapple.py
│   │   │   ├── yard_stick.py
│   │   │   └── crazy_radio.py
│   │   ├── core/           # Core configuration
│   │   └── models/         # Pydantic data models
│   ├── main.py             # Application entry point
│   ├── requirements.txt    # Python dependencies
│   └── .env.example        # Configuration template
├── frontend/               # React + TypeScript UI
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── services/       # API client
│   │   ├── stores/         # Zustand state management
│   │   └── types/          # TypeScript definitions
│   ├── package.json
│   └── vite.config.ts
└── docs/                   # Documentation
    ├── REBUILD_GUIDE.md
    ├── DEVICE_IMPLEMENTATIONS.md
    └── TROUBLESHOOTING.md
```

## 🎮 Usage

### API Endpoints

The backend provides a comprehensive REST API. Access the interactive documentation at `http://localhost:8000/docs`

**Key Endpoints:**
- `GET /api/v1/devices/` - List all registered devices
- `POST /api/v1/devices/` - Add a new device
- `POST /api/v1/devices/discover` - Auto-discover USB devices
- `POST /api/v1/devices/{id}/connect` - Connect to a device
- `POST /api/v1/devices/{id}/scan` - Start frequency scan
- `GET /api/v1/devices/{id}/scan/results` - Get scan results
- `WS /api/v1/ws` - WebSocket for real-time updates

### Example: Auto-Discover and Scan

```bash
# Auto-discover connected USB devices
curl -X POST http://localhost:8000/api/v1/devices/discover

# List discovered devices
curl http://localhost:8000/api/v1/devices/

# Start a frequency scan (Yard Stick One example)
curl -X POST http://localhost:8000/api/v1/devices/yardstick-auto/scan \
  -H "Content-Type: application/json" \
  -d '{
    "start_freq": 433.0,
    "end_freq": 434.0,
    "step": 0.1,
    "dwell_time": 0.1
  }'

# Get scan results
curl http://localhost:8000/api/v1/devices/yardstick-auto/scan/results
```

### Frontend (Optional)

To run the React frontend:

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173` for the web dashboard.

## 🔧 Advanced Configuration

### Environment Variables

Copy `.env.example` to `backend/.env` and customize:

```bash
# WiFi Pineapple configuration
WIFI_PINEAPPLE_HOST=172.16.42.1
WIFI_PINEAPPLE_API_KEY=your_api_key_here

# Logging level
LOG_LEVEL=INFO  # DEBUG, INFO, WARNING, ERROR

# Server settings
HOST=0.0.0.0
PORT=8000
```

### Manual Device Addition

```bash
# Add WiFi Pineapple
curl -X POST http://localhost:8000/api/v1/devices/ \
  -H "Content-Type: application/json" \
  -d '{
    "device_type": "wifi_pineapple",
    "device_id": "pineapple-1",
    "name": "My Pineapple",
    "config": {"host": "172.16.42.1"}
  }'
```

## 📚 Documentation

For detailed documentation, see:

- **[QUICKSTART.md](QUICKSTART.md)** - Quick setup guide
- **[REBUILD_CHECKLIST.md](REBUILD_CHECKLIST.md)** - Step-by-step rebuild process
- **[docs/REBUILD_GUIDE.md](docs/REBUILD_GUIDE.md)** - Architecture details
- **[docs/DEVICE_IMPLEMENTATIONS.md](docs/DEVICE_IMPLEMENTATIONS.md)** - Device driver details
- **[docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md)** - Common issues and solutions

## 🐛 Troubleshooting

### USB Device Not Detected

```bash
# Check USB devices
lsusb

# Check permissions
ls -la /dev/ttyUSB*

# Check groups
groups

# If not in groups, add and re-login:
sudo usermod -a -G dialout $USER
sudo usermod -a -G plugdev $USER
```

### Backend Won't Start

```bash
# Check Python version
python3 --version  # Should be 3.9+

# Activate venv
cd backend
source venv/bin/activate

# Check dependencies
pip list

# Reinstall if needed
pip install -r requirements.txt
```

### RfCat Not Found (Yard Stick One)

```bash
# Install RfCat
git clone https://github.com/atlas0fd00m/rfcat.git
cd rfcat
sudo python3 setup.py install
```

## ⚠️ Security Notice

This tool is designed for **authorized security testing only**.

**Legal Requirements:**
- ✅ Obtain written authorization before testing any systems
- ✅ Comply with local RF transmission regulations (FCC, Ofcom, etc.)
- ✅ Follow responsible disclosure practices
- ✅ Respect privacy laws and regulations

**Prohibited Uses:**
- ❌ Unauthorized access to computer systems
- ❌ Unlicensed RF transmission
- ❌ Interference with critical infrastructure
- ❌ Malicious attacks or data theft

**The developers are not responsible for misuse of this software.**

## 📄 License

This project is licensed for educational and authorized security testing purposes only. See [LICENSE](LICENSE) for details.

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

Ensure all code follows security best practices and includes proper error handling.

## 💬 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/Wav3Fr3ak3r/issues)
- **Documentation**: See `docs/` directory
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/Wav3Fr3ak3r/discussions)

---

**Built with ❤️ for the security research community**
