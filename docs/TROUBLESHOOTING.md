# Troubleshooting Guide

Complete troubleshooting reference for common issues.

---

## USB Device Issues

### Device Not Detected in WSL

**Symptoms:**
- `lsusb` doesn't show your device
- Auto-discovery finds 0 devices

**Solutions:**

1. **Check Windows USB binding**
   ```powershell
   # In PowerShell (Admin)
   usbipd list
   # Ensure device shows "Shared"
   ```

2. **Attach to WSL**
   ```powershell
   usbipd attach --wsl --busid X-X
   ```

3. **Verify in WSL**
   ```bash
   lsusb
   # Should see your device
   ```

4. **Check permissions**
   ```bash
   # Add to groups
   sudo usermod -a -G dialout $USER
   sudo usermod -a -G plugdev $USER

   # Logout and login to WSL
   exit
   wsl
   ```

### Crazy Radio Shows Wrong VID:PID

**Problem**: Device shows `1915:0102` (bootloader) instead of `1915:7777` (runtime)

**Solution**: Flash runtime firmware

```bash
# Clone firmware repo
cd ~
git clone https://github.com/bitcraze/crazyradio-firmware.git
cd crazyradio-firmware

# Install dependencies
sudo apt install sdcc binutils

# Build firmware
make

# Flash device (follow repo instructions)
```

### Yard Stick Shows 0000:0006

**Problem**: Invalid VID:PID indicates enumeration failure

**Solutions**:

1. **Try different USB port**
   - Unplug and replug device
   - Use USB 2.0 port (not 3.0)

2. **Check USB cable**
   - Use high-quality data cable
   - Some cables are charge-only

3. **Update udev rules**
   ```bash
   sudo nano /etc/udev/rules.d/99-rf-devices.rules
   ```
   Add:
   ```
   SUBSYSTEM=="usb", ATTRS{idVendor}=="1d50", ATTRS{idProduct}=="6098", MODE="0666"
   ```
   Reload:
   ```bash
   sudo udevadm control --reload-rules
   sudo udevadm trigger
   ```

4. **Check device in Windows first**
   ```powershell
   # In PowerShell
   Get-PnpDevice | Where-Object {$_.FriendlyName -like "*Yard*"}
   ```

---

## Backend Issues

### Backend Won't Start

**Error**: Module not found or import errors

**Solution**:

```bash
# In WSL
cd /mnt/c/Users/Jake/Desktop/Wav3Fr3ak3r/backend

# Recreate virtual environment
rm -rf venv
python3 -m venv venv
source venv/bin/activate

# Reinstall dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### RfCat Not Installed

**Error**: `ImportError: No module named 'rflib'`

**Solution**:

```bash
# Install RfCat
cd ~
git clone https://github.com/atlas0fd00m/rfcat.git
cd rfcat
sudo python3 setup.py install

# Test
rfcat -h
```

### Port 8000 Already in Use

**Error**: `Address already in use`

**Solution**:

```bash
# Find process using port 8000
sudo lsof -i :8000
# or
sudo netstat -tulpn | grep 8000

# Kill process
kill -9 <PID>

# Or use different port in config.py
# PORT: int = 8001
```

### Backend Can't Connect to Devices

**Error**: Device connection fails

**Check device status**:

```bash
# Yard Stick
ls -la /dev/ttyUSB*
# Should show /dev/ttyUSB0 (or similar)

# Crazy Radio
python3 << EOF
import usb.core
device = usb.core.find(idVendor=0x1915, idProduct=0x7777)
print(f"Crazy Radio: {'Found' if device else 'Not found'}")
EOF

# WiFi Pineapple
ping -c 2 172.16.42.1
```

---

## Frontend Issues

### Frontend Can't Connect to Backend

**Symptoms:**
- API requests fail
- Network errors in console

**Solutions**:

1. **Check backend is running**
   ```bash
   # In WSL
   curl http://localhost:8000/health
   # Should return: {"status":"healthy","version":"2.0.0"}
   ```

2. **Check Windows can reach WSL**
   ```powershell
   # In PowerShell
   Invoke-RestMethod -Uri http://localhost:8000/health
   ```

3. **Check Vite proxy config**
   Verify `vite.config.ts` has correct proxy:
   ```typescript
   proxy: {
     '/api': {
       target: 'http://localhost:8000',
       changeOrigin: true,
     },
   }
   ```

4. **Try direct connection**
   Update frontend to use direct IP:
   ```env
   # .env.local
   VITE_API_URL=http://localhost:8000/api/v1
   ```

### Blank Page / White Screen

**Cause**: JavaScript error preventing React from rendering

**Solution**:

1. **Open browser console** (F12)
2. **Check for errors**
3. **Common fixes**:
   - Missing import
   - TypeScript errors
   - Incorrect component syntax

4. **Rebuild**
   ```powershell
   rm -rf node_modules package-lock.json
   npm install
   npm run dev
   ```

### WebSocket Connection Fails

**Error**: WebSocket closed or connection refused

**Solution**:

1. **Check WebSocket URL**
   ```typescript
   // Should be:
   const WS_URL = 'ws://localhost:8000/api/v1/ws/events'
   ```

2. **Verify backend WebSocket endpoint**
   ```bash
   # In backend code, ensure WebSocket route exists
   # /api/v1/ws/events
   ```

3. **Check CORS settings**
   Backend should allow WebSocket connections from frontend origin.

---

## Network Issues

### WSL Can't Reach Internet

**Solution**:

```bash
# Check DNS
cat /etc/resolv.conf

# If empty, add nameserver
echo "nameserver 8.8.8.8" | sudo tee -a /etc/resolv.conf

# Test
ping -c 2 google.com
```

### Windows Can't Reach WSL Backend

**Problem**: `localhost:8000` not accessible from Windows

**Solution**:

1. **Check backend binds to 0.0.0.0** (not 127.0.0.1)
   ```python
   # config.py
   HOST: str = "0.0.0.0"
   ```

2. **Check Windows Firewall**
   ```powershell
   # Add rule for port 8000
   New-NetFirewallRule -DisplayName "WSL Backend" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
   ```

3. **Check WSL2 networking mode**
   ```powershell
   # In PowerShell
   wsl --status
   # Ensure using WSL2 (not WSL1)
   ```

### WiFi Pineapple Not Reachable

**Problem**: Can't ping or connect to 172.16.42.1

**Solutions**:

1. **Check physical connection**
   - Pineapple connected via USB
   - Ethernet adapter recognized
   - Windows shows network adapter

2. **Check Windows network adapter**
   ```powershell
   Get-NetAdapter | Where-Object {$_.InterfaceDescription -like "*ASIX*"}
   ```

3. **Set static IP** (if needed)
   - Open Network Connections
   - Find ASIX adapter
   - Set IP: 172.16.42.100
   - Subnet: 255.255.255.0

4. **Test in Windows first**
   ```powershell
   Test-NetConnection -ComputerName 172.16.42.1 -Port 1471
   ```

---

## Permission Issues

### USB Device Access Denied

**Error**: `Permission denied` when accessing USB device

**Solution**:

```bash
# Add user to groups
sudo usermod -a -G dialout $USER
sudo usermod -a -G plugdev $USER

# Update udev rules
sudo nano /etc/udev/rules.d/99-rf-devices.rules
# Add rules from REBUILD_GUIDE.md

# Reload
sudo udevadm control --reload-rules
sudo udevadm trigger

# Logout/login
exit
wsl
```

### Can't Bind USB Device (usbipd)

**Error**: Access denied when running `usbipd bind`

**Solution**:

```powershell
# Must run PowerShell as Administrator
# Right-click PowerShell -> Run as Administrator
usbipd bind --busid X-X
```

---

## Performance Issues

### Backend Slow or Unresponsive

**Solutions**:

1. **Check CPU usage**
   ```bash
   top
   # Look for python processes
   ```

2. **Reduce scan frequency**
   - Increase dwell time
   - Reduce step size
   - Limit frequency range

3. **Check logs for errors**
   ```bash
   tail -f wav3fr3ak3r.log
   ```

### Frontend Laggy

**Solutions**:

1. **Reduce polling frequency**
   ```typescript
   // In Dashboard.tsx
   // Change from 2000ms to 5000ms
   setInterval(() => {
     fetchScanResults(selectedDevice)
   }, 5000)
   ```

2. **Limit displayed results**
   ```typescript
   // Show only last 100 results
   const displayResults = results.slice(-100)
   ```

3. **Clear old scan data**
   - Stop scan before starting new one
   - Clear results between scans

---

## Build/Compilation Issues

### TypeScript Errors

**Error**: Type errors when running `npm run dev`

**Solution**:

```powershell
# Update TypeScript
npm install -D typescript@latest

# Regenerate types
npm run build

# Check tsconfig.json is correct
```

### Vite Build Fails

**Error**: Build errors or warnings

**Solution**:

```powershell
# Clear Vite cache
rm -rf node_modules/.vite

# Rebuild
npm run dev
```

### Python Import Errors

**Error**: `ModuleNotFoundError`

**Solution**:

```bash
# Ensure venv is activated
source venv/bin/activate

# Reinstall package
pip install <package-name>

# Or reinstall all
pip install -r requirements.txt --force-reinstall
```

---

## Debugging Tips

### Enable Debug Logging

**Backend**:
```python
# config.py
LOG_LEVEL: str = "DEBUG"
```

**Frontend**:
```typescript
// Add console logs
console.log('Device:', device)
console.log('API Response:', response)
```

### Check API Endpoints

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test devices endpoint
curl http://localhost:8000/api/v1/devices/

# Test auto-discover
curl -X POST http://localhost:8000/api/v1/devices/discover
```

### Monitor WebSocket Traffic

In browser console:
```javascript
// Open WebSocket
const ws = new WebSocket('ws://localhost:8000/api/v1/ws/events')

ws.onmessage = (event) => {
  console.log('WS Message:', JSON.parse(event.data))
}

ws.onerror = (error) => {
  console.error('WS Error:', error)
}
```

### Check USB Device Logs

```bash
# WSL kernel logs
dmesg | tail -20

# USB device messages
dmesg | grep -i usb

# Serial device messages
dmesg | grep -i tty
```

---

## Common Error Messages

### "Broken pipe"

**Cause**: Device disconnected during operation

**Solution**:
- Check physical connection
- Reconnect device
- Restart backend

### "Device not found"

**Cause**: Device not attached to WSL or wrong VID:PID

**Solution**:
- Verify `lsusb` shows device
- Check VID:PID matches code
- Reattach device with usbipd

### "Address already in use"

**Cause**: Port 8000 already taken

**Solution**:
- Kill existing process
- Use different port
- Restart WSL

### "CORS error"

**Cause**: Frontend origin not allowed by backend

**Solution**:
```python
# backend/app/core/config.py
CORS_ORIGINS: List[str] = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
```

---

## Getting Help

If you're still stuck:

1. **Check logs**
   - Backend: `backend/wav3fr3ak3r.log`
   - Frontend: Browser console (F12)

2. **Verify setup**
   - USB devices attached
   - Backend running in WSL
   - Frontend running in Windows

3. **Document the issue**
   - Error message
   - Steps to reproduce
   - Environment details

4. **Review documentation**
   - `REBUILD_GUIDE.md`
   - `DEVICE_IMPLEMENTATIONS.md`
   - `usb_device_identification.txt`
