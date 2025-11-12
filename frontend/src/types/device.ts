export enum DeviceType {
  WIFI_PINEAPPLE = 'wifi_pineapple',
  YARD_STICK_ONE = 'yard_stick_one',
  CRAZY_RADIO = 'crazy_radio',
  CRAZY_RADIO_PA = 'crazy_radio_pa',
}

export enum DeviceStatus {
  CONNECTED = 'connected',
  DISCONNECTED = 'disconnected',
  ERROR = 'error',
  BUSY = 'busy',
  IDLE = 'idle',
}

export interface DeviceInfo {
  device_id: string
  device_type: DeviceType
  name: string
  status: DeviceStatus
  serial_number?: string
  firmware_version?: string
  capabilities: string[]
  metadata: Record<string, any>
  last_seen?: string
}

export interface SignalData {
  device_id: string
  timestamp: string
  frequency: number
  signal_strength?: number
  bandwidth?: number
  modulation?: string
  data?: string
  metadata: Record<string, any>
}

export interface ScanConfig {
  device_id: string
  start_freq: number
  end_freq: number
  step?: number
  dwell_time?: number
  bandwidth?: number
}

export interface ScanResult {
  device_id: string
  frequency: number
  signal_strength: number
  timestamp: string
  metadata: Record<string, any>
}

export interface DeviceCommand {
  device_id: string
  command: string
  parameters: Record<string, any>
}

export interface DeviceResponse {
  device_id: string
  command: string
  success: boolean
  data?: Record<string, any>
  error?: string
  timestamp: string
}

export interface AddDeviceRequest {
  device_type: string
  device_id: string
  name: string
  config: Record<string, any>
}
