# Wav3Fr3ak3r Quick Start Guide

Get up and running with Wav3Fr3ak3r in 5 minutes!

## Prerequisites

- Python 3.9+
- Node.js 18+
- At least one RF device (WiFi Pineapple, Yard Stick One, Crazy Radio, or Crazy Radio PA)

## Quick Setup

### 1. Backend Setup (2 minutes)

```bash
# Navigate to backend
cd backend

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Start backend
python main.py
```

Backend will be running at `http://localhost:8000`

### 2. Frontend Setup (2 minutes)

```bash
# Open new terminal
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

Frontend will be running at `http://localhost:5173`

### 3. Add Your First Device (1 minute)

1. Open browser to `http://localhost:5173`
2. Click **"Auto-Discover"** button to automatically find connected devices
3. OR click **"Add Device"** to manually add:
   - Select device type
   - Enter device ID (e.g., "pineapple-1")
   - Add configuration (IP for WiFi Pineapple, serial port for Yard Stick)
4. Click **"Add Device"**
5. Click **"Connect"** on your device card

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
python main.py

# Check API status
curl http://localhost:8000/health

# View API docs
open http://localhost:8000/docs
```

### Frontend Management
```bash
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
