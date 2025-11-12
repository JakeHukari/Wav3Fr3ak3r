# Wav3Fr3ak3r - Unified RF Security Testing Platform

A powerful unified interface for controlling multiple RF security testing devices from a single dashboard.

## Supported Devices

- **WiFi Pineapple Mk7** - WiFi security testing and auditing
- **Yard Stick One** - Sub-1GHz radio transceiver (300-348 MHz, 391-464 MHz, 782-928 MHz)
- **Crazy Radio** - 2.4GHz radio dongle
- **Crazy Radio PA** - 2.4GHz radio with power amplifier

## Features

- Unified web-based dashboard for all devices
- Real-time signal monitoring and visualization
- Concurrent device operation
- Unified logging and reporting
- Cross-platform support (Windows, Linux, macOS)

## Architecture

```
Frontend (React + TypeScript + Tailwind)
    ↕ WebSocket/REST API
Backend (Python FastAPI)
    ↕ Device Libraries
RF Devices (WiFi Pineapple, Yard Stick One, Crazy Radio/PA)
```

## Quick Start

### Prerequisites

- Python 3.9+
- Node.js 18+
- USB drivers for RF devices
- Administrative/root privileges for device access

### Installation

1. **Backend Setup**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Frontend Setup**
```bash
cd frontend
npm install
```

### Running the Application

1. **Start Backend**
```bash
cd backend
python main.py
```

2. **Start Frontend**
```bash
cd frontend
npm run dev
```

3. Open browser to `http://localhost:5173`

## Project Structure

```
wav3fr3ak3r/
├── backend/              # Python FastAPI backend
│   ├── app/
│   │   ├── api/         # API routes
│   │   ├── devices/     # Device abstraction layers
│   │   ├── core/        # Core configuration
│   │   └── models/      # Data models
│   ├── main.py          # Application entry point
│   └── requirements.txt
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── services/    # API services
│   │   ├── hooks/       # Custom hooks
│   │   └── types/       # TypeScript types
│   └── package.json
└── docs/               # Documentation
```

## Security Notice

This tool is designed for **authorized security testing only**. Users are responsible for:
- Obtaining proper authorization before testing
- Compliance with local RF transmission regulations
- Following responsible disclosure practices
- Respecting privacy and legal boundaries

Unauthorized access to computer systems and radio frequencies is illegal.

## License

This project is for educational and authorized security testing purposes only.

## Contributing

Contributions welcome! Please ensure all code follows security best practices.
