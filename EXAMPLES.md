# Wav3Fr3ak3r - Usage Examples

Practical examples for using Wav3Fr3ak3r in real-world security testing scenarios.

> **⚠️ Legal Notice**: All examples assume you have written authorization to perform security testing. Unauthorized testing is illegal.

## Table of Contents

- [Device Setup](#device-setup)
- [WiFi Security Testing](#wifi-security-testing)
- [Sub-1GHz IoT Testing](#sub-1ghz-iot-testing)
- [2.4GHz Device Analysis](#24ghz-device-analysis)
- [Advanced Scenarios](#advanced-scenarios)

---

## Device Setup

### Auto-Discovery (Recommended)

The fastest way to get started - automatically discover and connect to all USB devices:

```bash
# Auto-discover connected devices
curl -X POST http://localhost:8000/api/v1/devices/discover

# Expected output:
# {
#   "success": true,
#   "discovered_count": 2,
#   "device_ids": ["yardstick-auto", "crazyradio-pa-auto"]
# }

# List discovered devices
curl http://localhost:8000/api/v1/devices/ | jq '.'
```

### Manual Device Addition

#### WiFi Pineapple Mk7

```bash
curl -X POST http://localhost:8000/api/v1/devices/ \
  -H "Content-Type: application/json" \
  -d '{
    "device_type": "wifi_pineapple",
    "device_id": "pineapple-main",
    "name": "Lab Pineapple",
    "config": {
      "host": "172.16.42.1",
      "api_key": "your_api_key_here"
    }
  }'

# Connect to it
curl -X POST http://localhost:8000/api/v1/devices/pineapple-main/connect
```

#### Yard Stick One

```bash
curl -X POST http://localhost:8000/api/v1/devices/ \
  -H "Content-Type: application/json" \
  -d '{
    "device_type": "yard_stick_one",
    "device_id": "yardstick-1",
    "name": "Primary YS1",
    "config": {
      "serial_port": "/dev/ttyUSB0"
    }
  }'

# Connect to it
curl -X POST http://localhost:8000/api/v1/devices/yardstick-1/connect
```

#### Crazy Radio PA

```bash
curl -X POST http://localhost:8000/api/v1/devices/ \
  -H "Content-Type: application/json" \
  -d '{
    "device_type": "crazy_radio_pa",
    "device_id": "crazyradio-1",
    "name": "Primary CrazyRadio"
  }'

# Connect to it
curl -X POST http://localhost:8000/api/v1/devices/crazyradio-1/connect
```

---

## WiFi Security Testing

### Scenario 1: WiFi Site Survey

**Goal**: Map all WiFi networks in the area for authorized penetration testing.

```bash
# Add WiFi Pineapple
curl -X POST http://localhost:8000/api/v1/devices/ \
  -H "Content-Type: application/json" \
  -d '{
    "device_type": "wifi_pineapple",
    "device_id": "pineapple-survey",
    "name": "Survey Device",
    "config": {"host": "172.16.42.1"}
  }'

# Connect
curl -X POST http://localhost:8000/api/v1/devices/pineapple-survey/connect

# Start WiFi scan (command depends on Pineapple API implementation)
curl -X POST http://localhost:8000/api/v1/devices/pineapple-survey/command \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "pineapple-survey",
    "command": "start_scan",
    "parameters": {"channel": "all"}
  }'

# Get results
curl http://localhost:8000/api/v1/devices/pineapple-survey | jq '.metadata'
```

### Scenario 2: Client Device Enumeration

**Goal**: Identify client devices connecting to authorized test network.

```bash
# Configure Pineapple in monitoring mode
curl -X POST http://localhost:8000/api/v1/devices/pineapple-survey/command \
  -H "Content-Type: application/json" \
  -d '{
    "command": "monitor_clients",
    "parameters": {
      "ssid": "TestNetwork-Lab",
      "duration": 300
    }
  }'
```

---

## Sub-1GHz IoT Testing

### Scenario 3: Smart Home Device Discovery

**Goal**: Identify 433MHz devices in authorized smart home environment.

```bash
DEVICE_ID="yardstick-auto"

# Scan common IoT frequency: 433.0 - 434.0 MHz
curl -X POST "http://localhost:8000/api/v1/scan/${DEVICE_ID}/start" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "'${DEVICE_ID}'",
    "start_freq": 433.0,
    "end_freq": 434.0,
    "step": 0.05,
    "dwell_time": 0.2
  }'

# Wait for scan to complete (or check periodically)
sleep 10

# Get results
curl "http://localhost:8000/api/v1/scan/${DEVICE_ID}/results" | jq '.'

# Example output:
# [
#   {
#     "device_id": "yardstick-auto",
#     "frequency": 433.92,
#     "signal_strength": -45.5,
#     "timestamp": "2025-11-12T10:30:00Z"
#   },
#   ...
# ]

# Stop scan
curl -X POST "http://localhost:8000/api/v1/scan/${DEVICE_ID}/stop"
```

### Scenario 4: Garage Door Opener Analysis

**Goal**: Analyze 315MHz garage door remote for security research.

```bash
DEVICE_ID="yardstick-1"

# Set specific frequency for garage door band
curl -X POST "http://localhost:8000/api/v1/devices/${DEVICE_ID}/command" \
  -H "Content-Type: application/json" \
  -d '{
    "command": "set_frequency",
    "parameters": {"frequency": 315.0}
  }'

# Set modulation (most garage doors use ASK/OOK)
curl -X POST "http://localhost:8000/api/v1/devices/${DEVICE_ID}/command" \
  -H "Content-Type: application/json" \
  -d '{
    "command": "set_modulation",
    "parameters": {"modulation": "ASK_OOK"}
  }'

# Start receiving mode to capture signals
# (Implementation depends on receive endpoint)
```

### Scenario 5: Tire Pressure Monitoring (TPMS) Research

**Goal**: Study TPMS signals for automotive security research.

```bash
# TPMS typically operates around 315 MHz (US) or 433 MHz (EU)
DEVICE_ID="yardstick-auto"
FREQ=315.0  # US TPMS

# Narrow band scan around TPMS frequency
curl -X POST "http://localhost:8000/api/v1/scan/${DEVICE_ID}/start" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "'${DEVICE_ID}'",
    "start_freq": 314.9,
    "end_freq": 315.1,
    "step": 0.01,
    "dwell_time": 0.5
  }'
```

---

## 2.4GHz Device Analysis

### Scenario 6: Bluetooth LE Device Discovery

**Goal**: Identify BLE devices for authorized IoT security testing.

```bash
DEVICE_ID="crazyradio-pa-auto"

# Scan BLE advertising channels: 2402, 2426, 2480 MHz
curl -X POST "http://localhost:8000/api/v1/scan/${DEVICE_ID}/start" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "'${DEVICE_ID}'",
    "start_freq": 2400,
    "end_freq": 2483,
    "step": 1.0,
    "dwell_time": 0.1
  }'

# Get results
curl "http://localhost:8000/api/v1/scan/${DEVICE_ID}/results" | jq '.'
```

### Scenario 7: Zigbee Network Analysis

**Goal**: Map Zigbee network topology for authorized smart home testing.

```bash
DEVICE_ID="crazyradio-pa-auto"

# Scan Zigbee channels (typically 2405-2480 MHz, 5 MHz spacing)
curl -X POST "http://localhost:8000/api/v1/scan/${DEVICE_ID}/start" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "'${DEVICE_ID}'",
    "start_freq": 2405,
    "end_freq": 2480,
    "step": 5.0,
    "dwell_time": 0.2
  }'
```

### Scenario 8: Drone Communication Research

**Goal**: Analyze drone control signals for security research.

```bash
DEVICE_ID="crazyradio-1"

# Most drones use 2.4GHz ISM band
# Scan entire band to identify active channels
curl -X POST "http://localhost:8000/api/v1/scan/${DEVICE_ID}/start" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "'${DEVICE_ID}'",
    "start_freq": 2400,
    "end_freq": 2500,
    "step": 2.0,
    "dwell_time": 0.15
  }'
```

---

## Advanced Scenarios

### Scenario 9: Multi-Device Concurrent Scanning

**Goal**: Scan both sub-1GHz and 2.4GHz bands simultaneously.

```bash
# Start Yard Stick One scanning sub-1GHz
curl -X POST "http://localhost:8000/api/v1/scan/yardstick-auto/start" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "yardstick-auto",
    "start_freq": 433.0,
    "end_freq": 434.0,
    "step": 0.1,
    "dwell_time": 0.1
  }' &

# Start Crazy Radio scanning 2.4GHz
curl -X POST "http://localhost:8000/api/v1/scan/crazyradio-pa-auto/start" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "crazyradio-pa-auto",
    "start_freq": 2400,
    "end_freq": 2483,
    "step": 1.0,
    "dwell_time": 0.1
  }' &

# Wait for both to complete
wait

# Collect results from both devices
echo "=== Yard Stick Results ==="
curl "http://localhost:8000/api/v1/scan/yardstick-auto/results" | jq '.'

echo "=== Crazy Radio Results ==="
curl "http://localhost:8000/api/v1/scan/crazyradio-pa-auto/results" | jq '.'
```

### Scenario 10: Automated Frequency Hopping Detection

**Goal**: Detect frequency-hopping spread spectrum (FHSS) devices.

```bash
DEVICE_ID="yardstick-auto"

# Fast scan with minimal dwell time to catch hoppers
curl -X POST "http://localhost:8000/api/v1/scan/${DEVICE_ID}/start" \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "'${DEVICE_ID}'",
    "start_freq": 902.0,
    "end_freq": 928.0,
    "step": 0.5,
    "dwell_time": 0.05
  }'

# Analyze results for patterns
curl "http://localhost:8000/api/v1/scan/${DEVICE_ID}/results" \
  | jq '[.[] | select(.signal_strength > -80)] | length'
```

### Scenario 11: Health Check and Monitoring

**Goal**: Monitor device health and connectivity status.

```bash
# Check all devices health
curl http://localhost:8000/api/v1/devices/health | jq '.'

# Get specific device info
curl http://localhost:8000/api/v1/devices/yardstick-auto | jq '.'

# Disconnect all devices
curl -X POST http://localhost:8000/api/v1/devices/disconnect-all

# Reconnect all devices
curl -X POST http://localhost:8000/api/v1/devices/connect-all
```

---

## Bash Automation Scripts

### Complete Scan Workflow

```bash
#!/bin/bash
# comprehensive-scan.sh - Full spectrum scan script

DEVICE_ID="${1:-yardstick-auto}"
START_FREQ="${2:-433.0}"
END_FREQ="${3:-434.0}"
OUTPUT_FILE="scan_results_$(date +%Y%m%d_%H%M%S).json"

echo "Starting comprehensive scan..."
echo "Device: $DEVICE_ID"
echo "Range: $START_FREQ - $END_FREQ MHz"

# Start scan
curl -X POST "http://localhost:8000/api/v1/scan/${DEVICE_ID}/start" \
  -H "Content-Type: application/json" \
  -d "{
    \"device_id\": \"${DEVICE_ID}\",
    \"start_freq\": ${START_FREQ},
    \"end_freq\": ${END_FREQ},
    \"step\": 0.1,
    \"dwell_time\": 0.1
  }"

echo "Scan started. Waiting for completion..."
sleep 15

# Get results
curl "http://localhost:8000/api/v1/scan/${DEVICE_ID}/results" > "$OUTPUT_FILE"

echo "Results saved to: $OUTPUT_FILE"

# Stop scan
curl -X POST "http://localhost:8000/api/v1/scan/${DEVICE_ID}/stop"

# Analyze results
SIGNAL_COUNT=$(jq '. | length' "$OUTPUT_FILE")
echo "Found $SIGNAL_COUNT signals"

# Show strongest signals
echo "Strongest signals:"
jq '[.[] | select(.signal_strength > -60)] | sort_by(.signal_strength) | reverse | .[0:5]' "$OUTPUT_FILE"
```

Usage:
```bash
chmod +x comprehensive-scan.sh
./comprehensive-scan.sh yardstick-auto 433.0 434.0
```

---

## WebSocket Real-Time Monitoring

### Python Example

```python
import asyncio
import websockets
import json

async def monitor_devices():
    uri = "ws://localhost:8000/api/v1/ws"

    async with websockets.connect(uri) as websocket:
        print("Connected to WebSocket")

        # Subscribe to device updates
        await websocket.send(json.dumps({
            "action": "subscribe",
            "channels": ["devices", "scans"]
        }))

        # Listen for updates
        while True:
            message = await websocket.recv()
            data = json.loads(message)

            print(f"Update: {data['type']}")
            print(f"Data: {json.dumps(data['payload'], indent=2)}")

asyncio.run(monitor_devices())
```

---

## Best Practices

1. **Always get authorization** before testing any systems
2. **Start with low power** settings to avoid interference
3. **Use narrow frequency ranges** initially, then expand
4. **Document all findings** with timestamps and signal characteristics
5. **Export results** regularly using the CSV export function
6. **Monitor device health** to ensure reliable operation
7. **Follow RF regulations** for your country/region

---

## Troubleshooting Common Issues

### Scan Not Finding Signals

```bash
# Check device is connected
curl http://localhost:8000/api/v1/devices/

# Verify frequency range is appropriate for device
# Yard Stick One: 300-348, 391-464, 782-928 MHz
# Crazy Radio PA: 2400-2525 MHz

# Try increasing dwell time
# Reduce step size for finer resolution
```

### Device Not Responding

```bash
# Disconnect and reconnect
curl -X POST http://localhost:8000/api/v1/devices/${DEVICE_ID}/disconnect
sleep 2
curl -X POST http://localhost:8000/api/v1/devices/${DEVICE_ID}/connect

# Check backend logs
tail -f backend/wav3fr3ak3r.log
```

---

## Next Steps

- Explore the interactive API documentation: `http://localhost:8000/docs`
- Read device-specific documentation in `docs/DEVICE_IMPLEMENTATIONS.md`
- Join the community discussions for more use cases
- Contribute your own examples!

**Happy (authorized) RF hacking! 📡**
