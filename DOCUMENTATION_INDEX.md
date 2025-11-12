# Wav3Fr3ak3r Documentation Index

**Complete documentation for rebuilding the project optimally**

Generated: 2025-11-12

---

## 📖 Documentation Overview

This documentation was created after thorough analysis of your hardware configuration and lessons learned from the initial build attempt. It provides a complete blueprint for rebuilding the project correctly.

---

## 🗺️ Document Guide

### Start Here

**1. [REBUILD_CHECKLIST.md](./REBUILD_CHECKLIST.md)** ⭐ **START HERE**
- Complete step-by-step rebuild checklist
- Phase-by-phase implementation guide
- Success criteria and verification steps
- **Use this as your primary guide**

### Core Documentation

**2. [docs/REBUILD_GUIDE.md](./docs/REBUILD_GUIDE.md)**
- System architecture overview
- Environment setup instructions
- Prerequisites and dependencies
- USB device configuration
- Detailed implementation guidance

**3. [docs/DEVICE_IMPLEMENTATIONS.md](./docs/DEVICE_IMPLEMENTATIONS.md)**
- Complete device driver implementations
- WiFi Pineapple Mk7 code
- Crazy Radio PA code
- Yard Stick One code
- Device manager implementation
- Testing procedures for each device

**4. [docs/FRONTEND_GUIDE.md](./docs/FRONTEND_GUIDE.md)**
- Frontend architecture
- React + TypeScript setup
- Component implementations
- State management with Zustand
- API service configuration
- Styling with Tailwind CSS

**5. [docs/TROUBLESHOOTING.md](./docs/TROUBLESHOOTING.md)**
- Common issues and solutions
- USB device problems
- Backend issues
- Frontend issues
- Network problems
- Debugging tips

### Reference Documentation

**6. [usb_device_identification.txt](./usb_device_identification.txt)**
- Your specific hardware configuration
- USB device mappings (BUSID, VID:PID)
- Device identification analysis
- Critical issues identified

---

## 🎯 Quick Start

### For First-Time Build

```
1. Read: REBUILD_CHECKLIST.md (overview)
2. Follow: REBUILD_CHECKLIST.md (step by step)
3. Reference: docs/* as needed
4. If stuck: docs/TROUBLESHOOTING.md
```

### For Specific Issues

| Problem | Documentation |
|---------|---------------|
| Device not detected | usb_device_identification.txt + TROUBLESHOOTING.md |
| Backend won't start | REBUILD_GUIDE.md Phase 3 + TROUBLESHOOTING.md |
| Frontend errors | FRONTEND_GUIDE.md + TROUBLESHOOTING.md |
| Can't connect to device | DEVICE_IMPLEMENTATIONS.md + TROUBLESHOOTING.md |
| General questions | Start with REBUILD_GUIDE.md |

---

## 🔑 Key Findings

### Your Hardware Configuration

Based on systematic testing (see `usb_device_identification.txt`):

| Device | BUSID | VID:PID | Status |
|--------|-------|---------|--------|
| WiFi Pineapple Mk7 | 2-2 | 0b95:772b | ✅ Working |
| Crazy Radio PA | 6-2 | 1915:0102 → 1915:7777 | ⚠️ Needs firmware flash |
| Yard Stick One | 5-3 | Should be 1d50:6098 | ⚠️ Driver issues |

### Architecture Decision

**Recommended: WSL Backend + Windows Frontend**

**Why:**
- Yard Stick One requires RfCat (Linux-only)
- Crazy Radio PA works best with native Linux libusb
- Frontend development better in Windows
- usbipd-win provides clean USB passthrough

```
┌─────────────────────────────────┐
│  Windows                        │
│  ┌─────────────────────────┐   │
│  │  Frontend (React)       │   │
│  │  Port: 5173             │   │
│  └───────────┬─────────────┘   │
│              │ HTTP/WS          │
│  ┌───────────▼─────────────┐   │
│  │  WSL (Ubuntu)           │   │
│  │  Backend (FastAPI)      │   │
│  │  Port: 8000             │   │
│  │  ├─ WiFi Pineapple      │   │
│  │  ├─ Crazy Radio PA      │   │
│  │  └─ Yard Stick One      │   │
│  └─────────────────────────┘   │
└─────────────────────────────────┘
```

---

## 📋 Implementation Phases

### Phase 1: Environment Setup (30 min)
- Install WSL2, usbipd-win, Node.js
- Configure WSL networking
- Setup user permissions
- Create udev rules

### Phase 2: USB Configuration (15 min)
- Bind devices with usbipd
- Attach to WSL
- Verify device detection
- Fix Crazy Radio firmware (if needed)
- Install RfCat

### Phase 3: Backend (2 hours)
- Create project structure
- Implement device drivers
- Setup API routes
- Configure WebSocket
- Test device connections

### Phase 4: Frontend (1 hour)
- Setup Vite + React + TypeScript
- Configure Tailwind CSS
- Implement components
- Setup state management
- Configure API client

### Phase 5: Integration (30 min)
- Test device discovery
- Test connections
- Test frequency scanning
- Verify WebSocket updates
- Test all features

**Total Time: ~4-5 hours**

---

## ⚠️ Critical Notes

### Before You Start

1. **Backup Current Work**
   ```bash
   mv backend backend.old
   mv frontend frontend.old
   ```

2. **Review Hardware Config**
   - Read `usb_device_identification.txt`
   - Understand your specific device VID:PIDs
   - Note any issues identified

3. **Check Prerequisites**
   - WSL2 installed
   - Administrator access
   - All USB devices available

### Common Pitfalls

❌ **Running backend in Windows PowerShell**
- RfCat won't work
- USB device access issues
- Solution: Run in WSL

❌ **Wrong Crazy Radio VID:PID in code**
- Code expects 1915:7777
- Device may show 1915:0102 (bootloader)
- Solution: Flash firmware OR update code

❌ **Yard Stick not enumerating**
- Shows 0000:0006 (invalid)
- Solution: Install drivers, try different port

❌ **Frontend can't reach backend**
- Backend bound to 127.0.0.1
- Solution: Bind to 0.0.0.0

### Success Tips

✅ Follow checklist sequentially
✅ Verify each step before proceeding
✅ Test after each phase
✅ Check logs when issues occur
✅ Reference troubleshooting doc frequently

---

## 🛠️ Tools & Commands

### Quick Reference

**Check USB devices (Windows)**:
```powershell
usbipd list
```

**Check USB devices (WSL)**:
```bash
lsusb
ls -la /dev/ttyUSB*
```

**Test backend**:
```bash
curl http://localhost:8000/health
```

**Test from Windows**:
```powershell
Invoke-RestMethod -Uri http://localhost:8000/health
```

**View logs**:
```bash
tail -f backend/wav3fr3ak3r.log
```

---

## 📚 Additional Resources

### Official Documentation
- **FastAPI**: https://fastapi.tiangolo.com
- **React**: https://react.dev
- **Vite**: https://vitejs.dev
- **Tailwind CSS**: https://tailwindcss.com
- **Zustand**: https://github.com/pmndrs/zustand

### RF Device Resources
- **RfCat**: https://github.com/atlas0fd00m/rfcat
- **Crazy Radio**: https://www.bitcraze.io/products/crazyradio-pa/
- **WiFi Pineapple**: https://shop.hak5.org/products/wifi-pineapple

### Tools
- **usbipd-win**: https://github.com/dorssel/usbipd-win
- **WSL Documentation**: https://learn.microsoft.com/en-us/windows/wsl/

---

## 🎓 Learning Path

### If You're New to...

**RF Security Testing**:
1. Start with WiFi Pineapple (easiest)
2. Move to Crazy Radio (2.4GHz basics)
3. Then Yard Stick One (sub-1GHz)

**WSL Development**:
1. Read REBUILD_GUIDE.md Phase 1
2. Practice basic WSL commands
3. Understand USB passthrough concept

**React + TypeScript**:
1. Review FRONTEND_GUIDE.md
2. Examine existing components
3. Modify small features first

---

## 🤝 Support

If you get stuck:

1. **Check documentation**
   - Start with TROUBLESHOOTING.md
   - Review relevant implementation guide

2. **Verify environment**
   - USB devices attached
   - Backend running in WSL
   - Frontend running in Windows

3. **Check logs**
   - Backend: `backend/wav3fr3ak3r.log`
   - Frontend: Browser console (F12)

4. **Review hardware config**
   - `usb_device_identification.txt`
   - Ensure devices match expected VID:PID

---

## 📝 Document Maintenance

These documents were created based on:
- USB device identification testing
- Architecture analysis
- Lessons learned from initial build
- Your specific hardware configuration

If hardware or requirements change:
- Update `usb_device_identification.txt`
- Review and update relevant sections
- Test thoroughly after changes

---

## ✅ Checklist for Success

Before starting rebuild:
- [ ] Read this index document
- [ ] Review hardware configuration
- [ ] Backup current work
- [ ] Check prerequisites installed

During rebuild:
- [ ] Follow REBUILD_CHECKLIST.md sequentially
- [ ] Verify each phase before proceeding
- [ ] Test frequently
- [ ] Reference docs as needed

After rebuild:
- [ ] Verify all features work
- [ ] Test with real hardware
- [ ] Document any issues
- [ ] Keep docs updated

---

**Ready to rebuild? Start with [REBUILD_CHECKLIST.md](./REBUILD_CHECKLIST.md)!** 🚀
