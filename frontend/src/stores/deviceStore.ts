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
