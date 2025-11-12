# Frontend Implementation Guide

Complete guide for building the React + TypeScript frontend.

---

## Architecture Overview

### Tech Stack
- **Framework**: React 18+ with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **State Management**: Zustand
- **HTTP Client**: Axios
- **Charts**: Recharts
- **Icons**: Lucide React

### Project Structure

```
frontend/
├── public/
│   └── vite.svg
├── src/
│   ├── assets/              # Static assets
│   ├── components/          # React components
│   │   ├── Dashboard.tsx    # Main dashboard
│   │   ├── DeviceCard.tsx   # Device display card
│   │   ├── ScanPanel.tsx    # Scan configuration/results
│   │   └── AddDeviceModal.tsx
│   ├── hooks/               # Custom React hooks
│   │   ├── useDevices.ts
│   │   └── useWebSocket.ts
│   ├── services/            # API services
│   │   └── api.ts           # API client
│   ├── stores/              # Zustand stores
│   │   └── deviceStore.ts
│   ├── types/               # TypeScript types
│   │   └── device.ts
│   ├── styles/              # Global styles
│   │   └── index.css
│   ├── App.tsx              # Root component
│   └── main.tsx             # Entry point
├── index.html               # HTML template
├── package.json             # Dependencies
├── tsconfig.json            # TypeScript config
├── tailwind.config.js       # Tailwind config
├── vite.config.ts           # Vite config
└── .env.example             # Environment variables

```

---

## Setup Instructions

### Step 1: Initialize Project

```bash
# In Windows PowerShell
cd C:\Users\Jake\Desktop\Wav3Fr3ak3r

# Create frontend directory
mkdir frontend
cd frontend

# Initialize Vite project
npm create vite@latest . -- --template react-ts

# Install dependencies
npm install
```

### Step 2: Install Additional Dependencies

```bash
npm install axios zustand recharts lucide-react
npm install -D tailwindcss postcss autoprefixer
npm install -D @types/node

# Initialize Tailwind
npx tailwindcss init -p
```

### Step 3: Configure Vite

**File: `vite.config.ts`**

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
    host: true,  // Allow access from other machines
    proxy: {
      // Proxy API requests to WSL backend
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

### Step 4: Configure Tailwind

**File: `tailwind.config.js`**

```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eff6ff',
          100: '#dbeafe',
          200: '#bfdbfe',
          300: '#93c5fd',
          400: '#60a5fa',
          500: '#3b82f6',
          600: '#2563eb',
          700: '#1d4ed8',
          800: '#1e40af',
          900: '#1e3a8a',
        },
        danger: {
          50: '#fef2f2',
          100: '#fee2e2',
          200: '#fecaca',
          300: '#fca5a5',
          400: '#f87171',
          500: '#ef4444',
          600: '#dc2626',
          700: '#b91c1c',
          800: '#991b1b',
          900: '#7f1d1d',
        },
      },
    },
  },
  plugins: [],
}
```

### Step 5: Global Styles

**File: `src/styles/index.css`**

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  font-family: Inter, system-ui, Avenir, Helvetica, Arial, sans-serif;
  line-height: 1.5;
  font-weight: 400;

  color-scheme: dark;
  color: rgba(255, 255, 255, 0.87);
  background-color: #0a0a0a;

  font-synthesis: none;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

body {
  margin: 0;
  min-width: 320px;
  min-height: 100vh;
}

#root {
  width: 100%;
}

/* Custom component styles */
@layer components {
  .btn {
    @apply px-4 py-2 rounded-lg font-medium transition-all duration-200
           focus:outline-none focus:ring-2 focus:ring-offset-2
           disabled:opacity-50 disabled:cursor-not-allowed;
  }

  .btn-primary {
    @apply btn bg-primary-600 hover:bg-primary-700 text-white
           focus:ring-primary-500;
  }

  .btn-secondary {
    @apply btn bg-gray-700 hover:bg-gray-600 text-white
           focus:ring-gray-500;
  }

  .btn-danger {
    @apply btn bg-danger-600 hover:bg-danger-700 text-white
           focus:ring-danger-500;
  }

  .card {
    @apply bg-gray-800 rounded-xl shadow-lg p-6 border border-gray-700;
  }

  .input {
    @apply w-full px-4 py-2 bg-gray-700 border border-gray-600 rounded-lg
           text-white placeholder-gray-400
           focus:outline-none focus:ring-2 focus:ring-primary-500
           focus:border-transparent;
  }

  .badge {
    @apply inline-flex items-center px-2.5 py-0.5 rounded-full
           text-xs font-medium;
  }

  .badge-success {
    @apply badge bg-green-900 text-green-200;
  }

  .badge-error {
    @apply badge bg-red-900 text-red-200;
  }

  .badge-warning {
    @apply badge bg-yellow-900 text-yellow-200;
  }

  .badge-info {
    @apply badge bg-blue-900 text-blue-200;
  }
}
```

---

## TypeScript Types

**File: `src/types/device.ts`**

```typescript
export enum DeviceType {
  WIFI_PINEAPPLE = 'wifi_pineapple',
  YARD_STICK_ONE = 'yard_stick_one',
  CRAZY_RADIO = 'crazy_radio',
  CRAZY_RADIO_PA = 'crazy_radio_pa',
}

export enum DeviceStatus {
  DISCONNECTED = 'disconnected',
  CONNECTED = 'connected',
  IDLE = 'idle',
  BUSY = 'busy',
  ERROR = 'error',
}

export interface DeviceInfo {
  device_id: string
  device_type: DeviceType
  name: string
  status: DeviceStatus
  capabilities: string[]
  firmware_version?: string
  serial_number?: string
  last_seen?: string
  metadata: Record<string, any>
}

export interface ScanConfig {
  device_id: string
  start_freq: number
  end_freq: number
  step: number
  dwell_time: number
}

export interface ScanResult {
  frequency: number
  signal_strength: number
  timestamp: string
  metadata: Record<string, any>
}

export interface AddDeviceRequest {
  device_type: string
  device_id: string
  name: string
  config: Record<string, any>
}
```

---

## API Service

**File: `src/services/api.ts`**

```typescript
import axios from 'axios'
import type {
  DeviceInfo,
  AddDeviceRequest,
  ScanConfig,
  ScanResult,
} from '../types/device'

const API_BASE_URL = import.meta.env.VITE_API_URL || '/api/v1'

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Device API
export const deviceApi = {
  listDevices: async (): Promise<DeviceInfo[]> => {
    const response = await api.get('/devices/')
    return response.data
  },

  getDevice: async (deviceId: string): Promise<DeviceInfo> => {
    const response = await api.get(`/devices/${deviceId}`)
    return response.data
  },

  addDevice: async (request: AddDeviceRequest) => {
    const response = await api.post('/devices/', request)
    return response.data
  },

  removeDevice: async (deviceId: string) => {
    const response = await api.delete(`/devices/${deviceId}`)
    return response.data
  },

  connectDevice: async (deviceId: string) => {
    const response = await api.post(`/devices/${deviceId}/connect`)
    return response.data
  },

  disconnectDevice: async (deviceId: string) => {
    const response = await api.post(`/devices/${deviceId}/disconnect`)
    return response.data
  },

  autoDiscover: async () => {
    const response = await api.post('/devices/discover')
    return response.data
  },

  connectAll: async () => {
    const response = await api.post('/devices/connect-all')
    return response.data
  },

  disconnectAll: async () => {
    const response = await api.post('/devices/disconnect-all')
    return response.data
  },
}

// Scan API
export const scanApi = {
  startScan: async (deviceId: string, config: ScanConfig) => {
    const response = await api.post(`/scan/${deviceId}/start`, config)
    return response.data
  },

  stopScan: async (deviceId: string) => {
    const response = await api.post(`/scan/${deviceId}/stop`)
    return response.data
  },

  getScanResults: async (deviceId: string): Promise<ScanResult[]> => {
    const response = await api.get(`/scan/${deviceId}/results`)
    return response.data
  },

  transmit: async (deviceId: string, frequency: number, data: string) => {
    const response = await api.post(`/scan/${deviceId}/transmit`, {
      frequency,
      data,
    })
    return response.data
  },

  receive: async (deviceId: string, frequency: number, timeout: number = 5.0) => {
    const response = await api.post(`/scan/${deviceId}/receive`, {
      frequency,
      timeout,
    })
    return response.data
  },
}

// WebSocket
export const createWebSocket = (onMessage: (data: any) => void) => {
  const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/api/v1/ws/events'
  const ws = new WebSocket(WS_URL)

  ws.onopen = () => {
    console.log('WebSocket connected')
  }

  ws.onmessage = (event) => {
    try {
      const data = JSON.parse(event.data)
      onMessage(data)
    } catch (error) {
      console.error('Error parsing WebSocket message:', error)
    }
  }

  ws.onerror = (error) => {
    console.error('WebSocket error:', error)
  }

  ws.onclose = () => {
    console.log('WebSocket disconnected')
  }

  return ws
}

export default api
```

---

## State Management

**File: `src/stores/deviceStore.ts`**

```typescript
import { create } from 'zustand'
import type { DeviceInfo, ScanResult } from '../types/device'

interface DeviceStore {
  devices: DeviceInfo[]
  scanResults: Record<string, ScanResult[]>
  selectedDevice: string | null

  setDevices: (devices: DeviceInfo[]) => void
  addDevice: (device: DeviceInfo) => void
  updateDevice: (deviceId: string, updates: Partial<DeviceInfo>) => void
  removeDevice: (deviceId: string) => void

  setScanResults: (deviceId: string, results: ScanResult[]) => void
  addScanResult: (deviceId: string, result: ScanResult) => void
  clearScanResults: (deviceId: string) => void

  setSelectedDevice: (deviceId: string | null) => void
}

export const useDeviceStore = create<DeviceStore>((set) => ({
  devices: [],
  scanResults: {},
  selectedDevice: null,

  setDevices: (devices) => set({ devices }),

  addDevice: (device) =>
    set((state) => ({
      devices: [...state.devices, device],
    })),

  updateDevice: (deviceId, updates) =>
    set((state) => ({
      devices: state.devices.map((device) =>
        device.device_id === deviceId ? { ...device, ...updates } : device
      ),
    })),

  removeDevice: (deviceId) =>
    set((state) => ({
      devices: state.devices.filter((device) => device.device_id !== deviceId),
      selectedDevice: state.selectedDevice === deviceId ? null : state.selectedDevice,
    })),

  setScanResults: (deviceId, results) =>
    set((state) => ({
      scanResults: {
        ...state.scanResults,
        [deviceId]: results,
      },
    })),

  addScanResult: (deviceId, result) =>
    set((state) => ({
      scanResults: {
        ...state.scanResults,
        [deviceId]: [...(state.scanResults[deviceId] || []), result],
      },
    })),

  clearScanResults: (deviceId) =>
    set((state) => ({
      scanResults: {
        ...state.scanResults,
        [deviceId]: [],
      },
    })),

  setSelectedDevice: (deviceId) => set({ selectedDevice: deviceId }),
}))
```

---

## Main Application Component

**File: `src/App.tsx`**

```typescript
import Dashboard from './components/Dashboard'
import './styles/index.css'

function App() {
  return <Dashboard />
}

export default App
```

**File: `src/main.tsx`**

```typescript
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
```

---

## Component Implementation

See detailed component implementations in the existing `frontend/src/components/` directory:

- `Dashboard.tsx` - Main dashboard with device list and scan panel
- `DeviceCard.tsx` - Individual device card with connect/disconnect controls
- `ScanPanel.tsx` - Frequency scan configuration and results visualization
- `AddDeviceModal.tsx` - Modal for manually adding devices

**Note**: These components are already implemented in your project and should work correctly once the backend is running in WSL.

---

## Running the Frontend

### Development Mode

```powershell
# In Windows PowerShell
cd C:\Users\Jake\Desktop\Wav3Fr3ak3r\frontend

# Start dev server
npm run dev

# Server will run on http://localhost:5173
```

### Production Build

```powershell
# Build for production
npm run build

# Preview production build
npm run preview
```

---

## Environment Variables

Create `.env.local` for custom configuration:

```env
# API URL (defaults to /api/v1 which proxies to localhost:8000)
VITE_API_URL=/api/v1

# WebSocket URL
VITE_WS_URL=ws://localhost:8000/api/v1/ws/events
```

---

## Testing the Frontend

### Manual Testing Checklist

1. **Dashboard Loads**
   - Open http://localhost:5173
   - Verify header displays correctly
   - Check buttons are clickable

2. **Auto-Discovery**
   - Click "Auto-Discover" button
   - Should trigger backend API call
   - Devices should appear if hardware connected

3. **Add Device Manually**
   - Click "Add Device"
   - Fill in form fields
   - Submit and verify device appears

4. **Device Connection**
   - Click "Connect" on device card
   - Status should change to "Connected"
   - Can disconnect successfully

5. **Frequency Scanning**
   - Select a device
   - Configure scan parameters
   - Start scan
   - Verify results appear in real-time
   - Check graph visualization
   - Export CSV functionality

---

**Continue to Troubleshooting Guide...**
