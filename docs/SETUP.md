# Wav3Fr3ak3r Setup Guide

This guide will walk you through setting up the Wav3Fr3ak3r unified RF security testing platform.

## Prerequisites

### Software Requirements

- **Python 3.9 or higher**
- **Node.js 18 or higher**
- **Git** (optional, for version control)

### Hardware Requirements

At least one of the following RF devices:
- WiFi Pineapple Mk7
- Yard Stick One
- Crazy Radio
- Crazy Radio PA

### Operating System Support

- **Windows 10/11** (WSL2 recommended for best compatibility)
- **Linux** (Ubuntu 20.04+, Debian, Arch, etc.)
- **macOS** (10.15+)

## Installation Steps

### 1. Backend Setup

#### Install Python Dependencies

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### Install RfCat (for Yard Stick One)

RfCat requires additional setup:

**Linux:**
```bash
# Install dependencies
sudo apt-get install python3-usb python3-numpy

# Install RfCat
pip install rfcat

# Add udev rules for USB access
sudo cp /path/to/rfcat/etc/udev/rules.d/20-rfcat.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules
```

**Windows:**
```bash
# Install Zadig for USB drivers
# Download from: https://zadig.akeo.ie/

# Use Zadig to install WinUSB driver for Yard Stick One
# Then install RfCat:
pip install rfcat
```

#### Install PyUSB (for Crazy Radio)

```bash
# Linux
sudo apt-get install libusb-1.0-0-dev
pip install pyusb

# Windows
# Download libusb: https://libusb.info/
# Extract to C:\libusb
# Set environment variable: LIBUSB_PATH=C:\libusb
pip install pyusb
```

#### Configure Environment

```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your settings
nano .env
```

Example `.env` configuration:
```env
HOST=0.0.0.0
PORT=8000
RELOAD=true

# WiFi Pineapple (if applicable)
WIFI_PINEAPPLE_HOST=172.16.42.1
WIFI_PINEAPPLE_API_KEY=your-api-key-here

LOG_LEVEL=INFO
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Development mode
npm run dev

# Production build
npm run build
```

### 3. Device Setup

#### WiFi Pineapple Mk7

1. Connect to WiFi Pineapple via Ethernet or WiFi
2. Access web interface at `http://172.16.42.1:1471`
3. Enable API access in Settings
4. Copy API key and add to `.env` file

#### Yard Stick One

**Linux:**
1. Plug in Yard Stick One
2. Check device is recognized: `ls /dev/ttyUSB*`
3. Add user to dialout group: `sudo usermod -a -G dialout $USER`
4. Log out and back in for changes to take effect

**Windows:**
1. Install drivers from: https://www.silabs.com/products/development-tools/software/usb-to-uart-bridge-vcp-drivers
2. Plug in Yard Stick One
3. Check COM port in Device Manager
4. Note the COM port (e.g., COM3)

#### Crazy Radio / Crazy Radio PA

**Linux:**
1. Plug in Crazy Radio
2. Check device: `lsusb | grep 1915:7777`
3. Add udev rule:
```bash
echo 'SUBSYSTEM=="usb", ATTRS{idVendor}=="1915", ATTRS{idProduct}=="7777", MODE="0666"' | sudo tee /etc/udev/rules.d/99-crazyradio.rules
sudo udevadm control --reload-rules
```

**Windows:**
1. Install Zadig: https://zadig.akeo.ie/
2. Plug in Crazy Radio
3. Open Zadig, select Crazy Radio PA
4. Install WinUSB driver

## Running the Application

### Start Backend Server

```bash
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
python main.py
```

The backend API will be available at: `http://localhost:8000`
API documentation: `http://localhost:8000/docs`

### Start Frontend Development Server

```bash
cd frontend
npm run dev
```

The frontend will be available at: `http://localhost:5173`

### Production Deployment

#### Backend
```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

#### Frontend
```bash
cd frontend
npm run build
# Serve the dist folder with your preferred web server
```

## First Use

1. Open browser to `http://localhost:5173`
2. Click "Auto-Discover" to automatically find connected devices
3. Or click "Add Device" to manually add devices
4. Select a device from the left panel
5. Configure scan parameters
6. Click "Start Scan" to begin frequency scanning

## Troubleshooting

### Device Not Detected

**Yard Stick One:**
- Ensure RfCat is properly installed: `rfcat --version`
- Check USB connection: `rfcat -r`
- On Linux, check permissions: `ls -l /dev/ttyUSB*`

**Crazy Radio:**
- Check USB connection: `lsusb | grep 1915:7777`
- Verify driver installation
- Try different USB port

**WiFi Pineapple:**
- Verify network connection: `ping 172.16.42.1`
- Check API is enabled in Pineapple web interface
- Verify API key is correct

### Permission Errors

**Linux:**
```bash
# Add user to required groups
sudo usermod -a -G dialout,plugdev $USER

# Apply udev rules
sudo udevadm control --reload-rules
sudo udevadm trigger

# Log out and back in
```

**Windows:**
- Run application as Administrator
- Check driver installation in Device Manager

### Connection Issues

- Ensure firewall allows connections on port 8000
- Check that backend is running: `curl http://localhost:8000/health`
- Verify frontend proxy settings in `vite.config.ts`

### Import Errors

If you get Python import errors:
```bash
# Reinstall dependencies
pip install --force-reinstall -r requirements.txt

# Check Python version
python --version  # Should be 3.9+
```

## Security Considerations

### Authorized Use Only

This tool is designed for authorized security testing only. Ensure you have:

- Written permission to test target systems
- Compliance with local RF regulations
- Understanding of legal implications
- Proper frequency licensing where required

### Network Security

- Use strong API keys for WiFi Pineapple
- Run backend on trusted network only
- Enable HTTPS for production deployments
- Implement authentication for multi-user setups

### RF Safety

- Respect frequency regulations in your region
- Use appropriate power levels
- Avoid interference with critical systems
- Follow RF exposure guidelines

## Additional Resources

- [API Documentation](http://localhost:8000/docs) - Interactive API docs
- [Device Capabilities](DEVICES.md) - Detailed device specifications
- [Examples](EXAMPLES.md) - Common use cases and examples
- [Contributing](../README.md) - How to contribute to the project

## Getting Help

If you encounter issues:

1. Check troubleshooting section above
2. Review device-specific documentation
3. Check backend logs: `backend/wav3fr3ak3r.log`
4. Open an issue on GitHub with:
   - Operating system and version
   - Device type and model
   - Error messages and logs
   - Steps to reproduce

## Next Steps

- Explore [Example Use Cases](EXAMPLES.md)
- Learn about [Device Capabilities](DEVICES.md)
- Set up [Advanced Configuration](ADVANCED.md)
- Contribute to the project
