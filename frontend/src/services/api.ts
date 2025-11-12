import axios from 'axios'
import type {
  DeviceInfo,
  AddDeviceRequest,
  DeviceCommand,
  DeviceResponse,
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
  // List all devices
  listDevices: async (): Promise<DeviceInfo[]> => {
    const response = await api.get('/devices/')
    return response.data
  },

  // Get device info
  getDevice: async (deviceId: string): Promise<DeviceInfo> => {
    const response = await api.get(`/devices/${deviceId}`)
    return response.data
  },

  // Add device
  addDevice: async (request: AddDeviceRequest) => {
    const response = await api.post('/devices/', request)
    return response.data
  },

  // Remove device
  removeDevice: async (deviceId: string) => {
    const response = await api.delete(`/devices/${deviceId}`)
    return response.data
  },

  // Connect device
  connectDevice: async (deviceId: string) => {
    const response = await api.post(`/devices/${deviceId}/connect`)
    return response.data
  },

  // Disconnect device
  disconnectDevice: async (deviceId: string) => {
    const response = await api.post(`/devices/${deviceId}/disconnect`)
    return response.data
  },

  // Send command
  sendCommand: async (command: DeviceCommand): Promise<DeviceResponse> => {
    const response = await api.post(`/devices/${command.device_id}/command`, command)
    return response.data
  },

  // Auto-discover devices
  autoDiscover: async () => {
    const response = await api.post('/devices/discover')
    return response.data
  },

  // Connect all devices
  connectAll: async () => {
    const response = await api.post('/devices/connect-all')
    return response.data
  },

  // Disconnect all devices
  disconnectAll: async () => {
    const response = await api.post('/devices/disconnect-all')
    return response.data
  },

  // Health check
  healthCheck: async () => {
    const response = await api.get('/devices/health')
    return response.data
  },
}

// Scan API
export const scanApi = {
  // Start scan
  startScan: async (deviceId: string, config: ScanConfig) => {
    const response = await api.post(`/scan/${deviceId}/start`, config)
    return response.data
  },

  // Stop scan
  stopScan: async (deviceId: string) => {
    const response = await api.post(`/scan/${deviceId}/stop`)
    return response.data
  },

  // Get scan results
  getScanResults: async (deviceId: string): Promise<ScanResult[]> => {
    const response = await api.get(`/scan/${deviceId}/results`)
    return response.data
  },

  // Transmit
  transmit: async (deviceId: string, frequency: number, data: string) => {
    const response = await api.post(`/scan/${deviceId}/transmit`, { frequency, data })
    return response.data
  },

  // Receive
  receive: async (deviceId: string, frequency: number, timeout: number = 5.0) => {
    const response = await api.post(`/scan/${deviceId}/receive`, { frequency, timeout })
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
