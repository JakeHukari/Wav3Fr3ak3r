import { useState } from 'react'
import { Radio, Wifi, Activity, Power, Settings, Trash2 } from 'lucide-react'
import type { DeviceInfo } from '../types/device'
import { DeviceStatus, DeviceType } from '../types/device'
import { deviceApi } from '../services/api'

interface DeviceCardProps {
  device: DeviceInfo
  onDeviceUpdate: () => void
  onSelect: () => void
}

const deviceIcons = {
  [DeviceType.WIFI_PINEAPPLE]: Wifi,
  [DeviceType.YARD_STICK_ONE]: Radio,
  [DeviceType.CRAZY_RADIO]: Activity,
  [DeviceType.CRAZY_RADIO_PA]: Activity,
}

const statusColors = {
  [DeviceStatus.CONNECTED]: 'bg-green-500',
  [DeviceStatus.DISCONNECTED]: 'bg-gray-500',
  [DeviceStatus.ERROR]: 'bg-red-500',
  [DeviceStatus.BUSY]: 'bg-yellow-500',
  [DeviceStatus.IDLE]: 'bg-blue-500',
}

const statusLabels = {
  [DeviceStatus.CONNECTED]: 'Connected',
  [DeviceStatus.DISCONNECTED]: 'Disconnected',
  [DeviceStatus.ERROR]: 'Error',
  [DeviceStatus.BUSY]: 'Busy',
  [DeviceStatus.IDLE]: 'Idle',
}

export default function DeviceCard({ device, onDeviceUpdate, onSelect }: DeviceCardProps) {
  const [loading, setLoading] = useState(false)

  const Icon = deviceIcons[device.device_type] || Radio

  const handleConnect = async () => {
    setLoading(true)
    try {
      if (device.status === DeviceStatus.DISCONNECTED) {
        await deviceApi.connectDevice(device.device_id)
      } else {
        await deviceApi.disconnectDevice(device.device_id)
      }
      onDeviceUpdate()
    } catch (error) {
      console.error('Error toggling device connection:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleRemove = async () => {
    if (!confirm(`Remove device ${device.name}?`)) return

    setLoading(true)
    try {
      await deviceApi.removeDevice(device.device_id)
      onDeviceUpdate()
    } catch (error) {
      console.error('Error removing device:', error)
    } finally {
      setLoading(false)
    }
  }

  const isConnected = [DeviceStatus.CONNECTED, DeviceStatus.IDLE, DeviceStatus.BUSY].includes(
    device.status
  )

  return (
    <div className="card hover:border-primary-500 transition-all cursor-pointer" onClick={onSelect}>
      <div className="flex items-start justify-between mb-4">
        <div className="flex items-center space-x-3">
          <div className="p-2 bg-primary-600 rounded-lg">
            <Icon className="w-6 h-6 text-white" />
          </div>
          <div>
            <h3 className="text-lg font-semibold text-white">{device.name}</h3>
            <p className="text-sm text-gray-400">{device.device_id}</p>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <span className={`inline-block w-3 h-3 rounded-full ${statusColors[device.status]}`} />
          <span className="text-sm text-gray-300">{statusLabels[device.status]}</span>
        </div>
      </div>

      <div className="space-y-2 mb-4">
        {device.serial_number && (
          <div className="text-sm">
            <span className="text-gray-400">Serial:</span>
            <span className="text-white ml-2">{device.serial_number}</span>
          </div>
        )}
        {device.firmware_version && (
          <div className="text-sm">
            <span className="text-gray-400">Firmware:</span>
            <span className="text-white ml-2">{device.firmware_version}</span>
          </div>
        )}
        <div className="flex flex-wrap gap-1 mt-2">
          {device.capabilities.slice(0, 3).map((cap) => (
            <span key={cap} className="badge-info">
              {cap.replace(/_/g, ' ')}
            </span>
          ))}
          {device.capabilities.length > 3 && (
            <span className="badge-info">+{device.capabilities.length - 3} more</span>
          )}
        </div>
      </div>

      <div className="flex space-x-2" onClick={(e) => e.stopPropagation()}>
        <button
          onClick={handleConnect}
          disabled={loading}
          className={`flex-1 flex items-center justify-center space-x-2 ${
            isConnected ? 'btn-danger' : 'btn-primary'
          }`}
        >
          <Power className="w-4 h-4" />
          <span>{isConnected ? 'Disconnect' : 'Connect'}</span>
        </button>
        <button className="btn-secondary" title="Settings">
          <Settings className="w-4 h-4" />
        </button>
        <button onClick={handleRemove} disabled={loading} className="btn-danger" title="Remove">
          <Trash2 className="w-4 h-4" />
        </button>
      </div>
    </div>
  )
}
