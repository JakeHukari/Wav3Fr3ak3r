# Wav3Fr3ak3r Rebuild Checklist

**Complete step-by-step checklist for rebuilding the project from scratch**

Based on lessons learned and hardware analysis performed on 2025-11-12.

---

## 📋 Pre-Flight Check

Before starting, ensure you have:

- [x] Hardware identified (see `usb_device_identification.txt`)
  - WiFi Pineapple Mk7 (BUSID 2-2, VID:PID 0b95:772b)
  - Crazy Radio PA (BUSID 6-2, VID:PID 1915:0102/7777)
  - Yard Stick One (BUSID 5-3)

- [ ] Windows 10/11 with WSL2 installed
- [ ] Administrator access
- [ ] All documentation reviewed:
  - `docs/REBUILD_GUIDE.md`
  - `docs/DEVICE_IMPLEMENTATIONS.md`
  - `docs/FRONTEND_GUIDE.md`
  - `docs/TROUBLESHOOTING.md`

---

## Phase 1: Environment Setup ⚙️

### 1.1 Windows Setup

```powershell
# Install WSL2 (if not installed)
wsl --install

# Install usbipd-win
winget install --interactive --exact dorssel.usbipd-win

# Install Node.js
winget install OpenJS.NodeJS.LTS

# Reboot if prompted
```

**Verify**:
```powershell
wsl --version  # Should show WSL version 2.x.x
node --version  # Should show v18.x.x or higher
usbipd --version
```

- [ ] WSL2 installed
- [ ] usbipd-win installed
- [ ] Node.js installed

### 1.2 WSL Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install -y python3 python3-pip python3-venv

# Install USB tools
sudo apt install -y libusb-1.0-0-dev libudev-dev python3-usb

# Install usbip
sudo apt install -y linux-tools-generic hwdata
sudo update-alternatives --install /usr/local/bin/usbip usbip /usr/lib/linux-tools/*-generic/usbip 20
```

**Verify**:
```bash
python3 --version  # Should be 3.9+
pip3 --version
usbip version
```

- [ ] Python 3.9+ installed
- [ ] USB development libraries installed
- [ ] usbip tools installed

### 1.3 Configure WSL

Create `/etc/wsl.conf`:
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
wsl --shutdown
wsl
```

- [ ] wsl.conf configured
- [ ] WSL restarted

### 1.4 User Permissions

```bash
# Add to USB groups
sudo usermod -a -G dialout $USER
sudo usermod -a -G plugdev $USER

# Logout and login
exit
wsl
```

- [ ] User added to groups
- [ ] Relogged into WSL

### 1.5 udev Rules

```bash
sudo nano /etc/udev/rules.d/99-rf-devices.rules
```

Add:
```
# Yard Stick One
SUBSYSTEM=="usb", ATTRS{idVendor}=="1d50", ATTRS{idProduct}=="6098", MODE="0666", GROUP="plugdev"

# Crazy Radio PA (bootloader)
SUBSYSTEM=="usb", ATTRS{idVendor}=="1915", ATTRS{idProduct}=="0102", MODE="0666", GROUP="plugdev"

# Crazy Radio PA (runtime)
SUBSYSTEM=="usb", ATTRS{idVendor}=="1915", ATTRS{idProduct}=="7777", MODE="0666", GROUP="plugdev"

# WiFi Pineapple
SUBSYSTEM=="usb", ATTRS{idVendor}=="0b95", ATTRS{idProduct}=="772b", MODE="0666", GROUP="plugdev"
```

Reload:
```bash
sudo udevadm control --reload-rules
sudo udevadm trigger
```

- [ ] udev rules created
- [ ] Rules reloaded

---

## Phase 2: USB Device Configuration 🔌

### 2.1 Bind Devices (Windows)

```powershell
# In PowerShell (Admin)
usbipd list

# Bind devices
usbipd bind --busid 2-2  # WiFi Pineapple
usbipd bind --busid 6-2  # Crazy Radio PA
usbipd bind --busid 5-3  # Yard Stick One
```

- [ ] All devices bound (show "Shared")

### 2.2 Attach to WSL

```powershell
# Attach devices
usbipd attach --wsl --busid 2-2
usbipd attach --wsl --busid 6-2
usbipd attach --wsl --busid 5-3

# Verify
usbipd list
# All should show "Attached"
```

- [ ] All devices attached to WSL

### 2.3 Verify in WSL

```bash
# Check USB devices
lsusb

# Should see:
# - ASIX Electronics Corp. AX88772B (Pineapple)
# - Nordic Semiconductor ASA (Crazy Radio)
# - Yard Stick One

# Check serial devices
ls -la /dev/ttyUSB* 2>/dev/null || echo "No serial yet"
```

- [ ] WiFi Pineapple visible (0b95:772b)
- [ ] Crazy Radio visible (1915:0102 or 1915:7777)
- [ ] Yard Stick visible

### 2.4 Fix Crazy Radio (if needed)

If Crazy Radio shows `1915:0102` (bootloader):

```bash
cd ~
git clone https://github.com/bitcraze/crazyradio-firmware.git
cd crazyradio-firmware

# Follow firmware flashing instructions in repo
# This switches device from bootloader to runtime mode
```

- [ ] Crazy Radio in runtime mode (1915:7777)

### 2.5 Install RfCat

```bash
cd ~
git clone https://github.com/atlas0fd00m/rfcat.git
cd rfcat
sudo python3 setup.py install

# Test
rfcat -h
```

- [ ] RfCat installed
- [ ] `rfcat -h` works

---

## Phase 3: Backend Implementation 🐍

### 3.1 Create Project Structure

```bash
cd /mnt/c/Users/Jake/Desktop/Wav3Fr3ak3r

# Backup old backend
mv backend backend.old

# Create new structure
mkdir -p backend/{app/{api,core,devices,models},tests}
cd backend
```

- [ ] Old backend backed up
- [ ] New structure created

### 3.2 Create requirements.txt

```bash
cat > requirements.txt << 'EOF'
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-multipart==0.0.6
websockets==12.0
pydantic==2.5.0
pydantic-settings==2.1.0
python-dotenv==1.0.0
httpx==0.25.2
aiohttp==3.9.1
pyusb==1.2.1
pyserial==3.5
loguru==0.7.2
pytest==7.4.3
pytest-asyncio==0.21.1
EOF
```

- [ ] requirements.txt created

### 3.3 Setup Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

- [ ] Virtual environment created
- [ ] Dependencies installed

### 3.4 Implement Backend Code

Copy implementations from `docs/DEVICE_IMPLEMENTATIONS.md`:

1. **Create base classes**:
   - `app/devices/base.py` (BaseDevice, DeviceType, DeviceStatus)
   - `app/models/device.py` (Data models)

2. **Implement device drivers**:
   - `app/devices/wifi_pineapple.py`
   - `app/devices/crazy_radio.py`
   - `app/devices/yard_stick.py`
   - `app/devices/manager.py`

3. **Create core configuration**:
   - `app/core/config.py`
   - `app/core/events.py`

4. **Implement API routes**:
   - `app/api/devices.py`
   - `app/api/scan.py`
   - `app/api/websocket.py`
   - `app/api/routes.py`

5. **Create main app**:
   - `app/main.py`

See `docs/DEVICE_IMPLEMENTATIONS.md` and `docs/REBUILD_GUIDE.md` for complete code.

- [ ] Base classes created
- [ ] Device drivers implemented
- [ ] Configuration created
- [ ] API routes implemented
- [ ] Main app created

### 3.5 Test Backend

```bash
# Activate venv
source venv/bin/activate

# Run backend
python app/main.py

# In another terminal, test:
curl http://localhost:8000/health
# Should return: {"status":"healthy","version":"2.0.0"}

# Test devices endpoint
curl http://localhost:8000/api/v1/devices/
# Should return: []

# Test auto-discover
curl -X POST http://localhost:8000/api/v1/devices/discover
# Should find connected devices
```

- [ ] Backend starts without errors
- [ ] Health endpoint responds
- [ ] Auto-discover works

---

## Phase 4: Frontend Implementation ⚛️

### 4.1 Setup Frontend Project

```powershell
# In Windows PowerShell
cd C:\Users\Jake\Desktop\Wav3Fr3ak3r

# Backup old frontend
Rename-Item frontend frontend.old

# Create new frontend
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
```

- [ ] Old frontend backed up
- [ ] New Vite project created

### 4.2 Install Dependencies

```powershell
npm install axios zustand recharts lucide-react
npm install -D tailwindcss postcss autoprefixer @types/node

npx tailwindcss init -p
```

- [ ] Dependencies installed
- [ ] Tailwind initialized

### 4.3 Configure Vite

Create `vite.config.ts`:
```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  server: {
    port: 5173,
    host: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://localhost:8000',
        ws: true,
      },
    },
  },
})
```

- [ ] Vite configured

### 4.4 Configure Tailwind

Update `tailwind.config.js` (see `docs/FRONTEND_GUIDE.md`)

- [ ] Tailwind configured

### 4.5 Implement Frontend Code

Copy from `frontend.old/src/` or implement from `docs/FRONTEND_GUIDE.md`:

1. **Types**: `src/types/device.ts`
2. **API Service**: `src/services/api.ts`
3. **State Store**: `src/stores/deviceStore.ts`
4. **Components**:
   - `src/components/Dashboard.tsx`
   - `src/components/DeviceCard.tsx`
   - `src/components/ScanPanel.tsx`
   - `src/components/AddDeviceModal.tsx`
5. **Styles**: `src/styles/index.css`
6. **App**: `src/App.tsx` and `src/main.tsx`

- [ ] Types implemented
- [ ] API service created
- [ ] State store created
- [ ] Components implemented
- [ ] Styles configured

### 4.6 Test Frontend

```powershell
npm run dev

# Open browser to http://localhost:5173
```

- [ ] Frontend loads without errors
- [ ] Dashboard displays
- [ ] Buttons work

---

## Phase 5: Integration Testing 🧪

### 5.1 Test Device Discovery

1. **Start backend** (in WSL)
   ```bash
   cd /mnt/c/Users/Jake/Desktop/Wav3Fr3ak3r/backend
   source venv/bin/activate
   python app/main.py
   ```

2. **Start frontend** (in Windows PowerShell)
   ```powershell
   cd C:\Users\Jake\Desktop\Wav3Fr3ak3r\frontend
   npm run dev
   ```

3. **Open browser**: http://localhost:5173

4. **Click "Auto-Discover"**

Expected result: Devices appear if USB hardware connected and working

- [ ] Backend running in WSL
- [ ] Frontend running in Windows
- [ ] Auto-discover finds devices

### 5.2 Test WiFi Pineapple

1. **Add device manually**:
   - Click "Add Device"
   - Type: WiFi Pineapple Mk7
   - ID: pineapple-1
   - Host: 172.16.42.1

2. **Click "Connect"**

Expected: Status changes to "Connected"

- [ ] Pineapple manually added
- [ ] Connection successful

### 5.3 Test USB Devices

1. **Auto-discover should find**:
   - Crazy Radio PA
   - Yard Stick One

2. **Click "Connect" on each**

Expected: Both connect successfully

- [ ] Crazy Radio connects
- [ ] Yard Stick connects

### 5.4 Test Frequency Scanning

1. **Select a device**
2. **Configure scan**:
   - Start: 433.0 MHz (Yard Stick) or 2400 MHz (Crazy Radio)
   - End: 434.0 MHz or 2500 MHz
   - Step: 0.1 MHz
3. **Click "Start Scan"**

Expected: Results appear in real-time, graph updates

- [ ] Scan configuration works
- [ ] Scan starts successfully
- [ ] Results display in real-time
- [ ] Graph visualization works
- [ ] Can stop scan
- [ ] Can export CSV

---

## Phase 6: Final Verification ✅

### 6.1 Test All Features

- [ ] Device auto-discovery
- [ ] Manual device addition
- [ ] Device connection/disconnection
- [ ] Frequency scanning
- [ ] Real-time result updates
- [ ] Graph visualization
- [ ] CSV export
- [ ] WebSocket updates

### 6.2 Test Edge Cases

- [ ] Backend restart (devices persist)
- [ ] Frontend refresh (reconnects)
- [ ] USB device unplug/replug
- [ ] Multiple concurrent scans
- [ ] Error handling

### 6.3 Performance Check

- [ ] Scan completes in reasonable time
- [ ] UI remains responsive
- [ ] No memory leaks
- [ ] Backend handles multiple requests

---

## Phase 7: Documentation & Cleanup 📚

### 7.1 Create startup scripts

**backend-start.sh**:
```bash
#!/bin/bash
cd /mnt/c/Users/Jake/Desktop/Wav3Fr3ak3r/backend
source venv/bin/activate
python app/main.py
```

**frontend.bat**:
```batch
cd C:\Users\Jake\Desktop\Wav3Fr3ak3r\frontend
npm run dev
```

Make executable:
```bash
chmod +x backend-start.sh
```

- [ ] Backend startup script created
- [ ] Frontend startup script created

### 7.2 Create README

Update main `README.md` with:
- Architecture overview
- Quick start instructions
- Reference to documentation
- Troubleshooting link

- [ ] README updated

### 7.3 Cleanup Old Files

```bash
# Remove old backups (once new system works)
rm -rf backend.old
rm -rf frontend.old
```

- [ ] Old files removed (optional)

---

## Success Criteria ✨

Your rebuild is successful when:

✅ All USB devices detected in WSL
✅ Backend runs in WSL without errors
✅ Frontend runs in Windows
✅ Auto-discovery finds connected devices
✅ Devices connect successfully
✅ Frequency scanning works
✅ Real-time results display
✅ Graph visualization renders
✅ CSV export functions
✅ No console errors

---

## Troubleshooting Reference

If you encounter issues, refer to:
- `docs/TROUBLESHOOTING.md` - Comprehensive troubleshooting guide
- `usb_device_identification.txt` - Your hardware configuration
- Backend logs: `backend/wav3fr3ak3r.log`
- Browser console: F12 in browser

---

## Next Steps After Rebuild

Once everything works:

1. **Test extensively** with real RF scenarios
2. **Document any issues** or improvements
3. **Consider enhancements**:
   - Additional device support
   - Advanced signal analysis
   - Automated testing
   - Deployment configuration

Good luck with your rebuild! 🚀
