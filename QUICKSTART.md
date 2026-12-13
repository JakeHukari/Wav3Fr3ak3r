# Wav3Fr3ak3r Quick Start Guide

Get up and running with Wav3Fr3ak3r in **3 minutes** with our automated setup!

## Prerequisites

**For WSL/Linux (Recommended):**
- WSL2 (Ubuntu 20.04+) or Linux
- Python 3.9+
- At least one RF device (WiFi Pineapple, Yard Stick One, or Crazy Radio PA)

**For Windows:**
- Install WSL2: `wsl --install`
- Install usbipd-win: `winget install dorssel.usbipd-win`
- Attach USB devices to WSL (see below)

## One-Command Setup (WSL/Linux)

```bash
# Clone and setup
git clone https://github.com/JakeHukari/Wav3Fr3ak3r
cd Wav3Fr3ak3r
./setup.sh
```

That's it! The setup script will:
-  Check all dependencies
-  Create virtual environment
-  Install Python packages
-  Check USB device permissions
-  Detect connected RF devices
-  Create launcher scripts

## Start the Backend

```bash
./start-backend.sh
```

Backend will be running at `http://localhost:8000`

**View API Documentation:** http://localhost:8000/docs

## Check Device Status

```bash
./check-devices.sh
```

This shows:
- Connected USB devices
- RF device detection status
- Backend server status
- API health check

## USB Device Setup (WSL on Windows)

### Step 1: Bind Devices (PowerShell as Admin)

```powershell
# List devices
usbipd list

# Bind your RF devices
usbipd bind --busid <BUSID>
```

### Step 2: Attach to WSL

```powershell
# Attach devices
usbipd attach --wsl --busid <BUSID>
```

### Step 3: Verify in WSL

```bash
lsusb
# You should see your RF devices listed
```

## First Scan

1. Click on your device card to select it
2. Configure scan parameters:
   - **Start Frequency:** 2400 MHz
   - **End Frequency:** 2500 MHz
   - **Step:** 1 MHz
   - **Dwell Time:** 0.1 seconds
3. Click **"Start Scan"**
4. Watch real-time results appear!

## Common Frequency Ranges

### WiFi Pineapple
- 2.4 GHz WiFi: 2400-2500 MHz
- 5 GHz WiFi: 5150-5850 MHz

### Yard Stick One
- 315 MHz (US remotes/sensors)
- 433 MHz (EU/International IoT)
- 915 MHz (US ISM band)

### Crazy Radio / Crazy Radio PA
- 2.4 GHz ISM: 2400-2525 MHz
- Bluetooth: 2402-2480 MHz
- Zigbee: 2405-2480 MHz

## Quick Commands

### Backend Management
```bash
# Start backend
./start-backend.sh

# Stop backend
./stop-backend.sh

# Check status
./check-devices.sh

# Check API status
curl http://localhost:8000/health

# View API docs
open http://localhost:8000/docs
```

### Using the API Directly

```bash
# Auto-discover USB devices
curl -X POST http://localhost:8000/api/v1/devices/discover

# List all devices
curl http://localhost:8000/api/v1/devices/

# Connect to a device
curl -X POST http://localhost:8000/api/v1/devices/{device_id}/connect

# Start a scan (example: Yard Stick One scanning 433 MHz ISM band)
curl -X POST "http://localhost:8000/api/v1/scan/{device_id}/start" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "yardstick-auto",
    "start_freq": 433.0,
    "end_freq": 434.0,
    "step": 0.1,
    "dwell_time": 0.1
  }'

# Get scan results
curl http://localhost:8000/api/v1/scan/{device_id}/results
```

### Frontend Management (Optional)
```bash
# Install dependencies
cd frontend
npm install

# Development mode
npm run dev

# Production build
npm run build

# Preview production build
npm run preview
```

## Troubleshooting

### Device Not Found?
```bash
# Check USB devices
lsusb  # Linux
# or
ls /dev/tty*  # Mac/Linux

# Check permissions
sudo usermod -a -G dialout $USER  # Linux
```

### Backend Won't Start?
```bash
# Check Python version
python --version  # Should be 3.9+

# Reinstall dependencies
pip install --force-reinstall -r requirements.txt
```

### Frontend Won't Build?
```bash
# Clear node modules and reinstall
rm -rf node_modules package-lock.json
npm install
```

## Next Steps

- **Explore Features:** Try different scan configurations
- **Read Docs:** Check out `docs/SETUP.md` for detailed setup
- **Learn Devices:** Read `docs/DEVICES.md` for device capabilities
- **Advanced Usage:** See `docs/EXAMPLES.md` for real-world examples

## API Quick Reference

### List Devices
```bash
curl http://localhost:8000/api/v1/devices/
```

### Connect Device
```bash
curl -X POST http://localhost:8000/api/v1/devices/{device_id}/connect
```

### Start Scan
```bash
curl -X POST http://localhost:8000/api/v1/scan/{device_id}/start \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "device-1",
    "start_freq": 2400,
    "end_freq": 2500,
    "step": 1,
    "dwell_time": 0.1
  }'
```

### Get Scan Results
```bash
curl http://localhost:8000/api/v1/scan/{device_id}/results
```

## Safety Reminders

1. **Get Authorization** - Always have written permission to test
2. **Check Regulations** - Verify frequency allocations in your region
3. **Use Minimal Power** - Start with lowest power settings
4. **Document Everything** - Keep records of tests and findings
5. **Be Ethical** - Follow responsible disclosure practices

## Getting Help

- **Setup Issues:** See `docs/SETUP.md`
- **Device Issues:** See `docs/DEVICES.md`
- **API Reference:** Visit `http://localhost:8000/docs`
- **GitHub Issues:** Report bugs and request features

## Pro Tips

1. **Use Auto-Discover** - Fastest way to add USB devices
2. **Export Results** - Click "Export CSV" to save scan data
3. **Multiple Devices** - Run simultaneous scans on different frequency ranges
4. **WebSocket Updates** - Real-time device status updates automatically
5. **Keyboard Shortcuts** - Click device cards to quickly switch between devices

Happy Frequency Hacking!
