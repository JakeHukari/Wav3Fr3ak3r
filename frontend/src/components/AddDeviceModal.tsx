import { useState } from 'react'
import { X } from 'lucide-react'
import { deviceApi } from '../services/api'
import type { AddDeviceRequest } from '../types/device'

interface AddDeviceModalProps {
  isOpen: boolean
  onClose: () => void
  onDeviceAdded: () => void
}

export default function AddDeviceModal({ isOpen, onClose, onDeviceAdded }: AddDeviceModalProps) {
  const [deviceType, setDeviceType] = useState('wifi_pineapple')
  const [deviceId, setDeviceId] = useState('')
  const [name, setName] = useState('')
  const [config, setConfig] = useState<Record<string, any>>({})
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  if (!isOpen) return null

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const request: AddDeviceRequest = {
        device_type: deviceType,
        device_id: deviceId,
        name: name || `${deviceType}-${deviceId}`,
        config,
      }

      await deviceApi.addDevice(request)
      onDeviceAdded()
      onClose()

      // Reset form
      setDeviceId('')
      setName('')
      setConfig({})
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to add device')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-gray-800 rounded-xl shadow-2xl max-w-md w-full mx-4">
        <div className="flex items-center justify-between p-6 border-b border-gray-700">
          <h2 className="text-2xl font-bold text-white">Add Device</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-white">
            <X className="w-6 h-6" />
          </button>
        </div>

        <form onSubmit={handleSubmit} className="p-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Device Type</label>
            <select
              value={deviceType}
              onChange={(e) => {
                setDeviceType(e.target.value)
                setConfig({})
              }}
              className="input"
            >
              <option value="wifi_pineapple">WiFi Pineapple Mk7</option>
              <option value="yard_stick_one">Yard Stick One</option>
              <option value="crazy_radio">Crazy Radio</option>
              <option value="crazy_radio_pa">Crazy Radio PA</option>
            </select>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Device ID</label>
            <input
              type="text"
              value={deviceId}
              onChange={(e) => setDeviceId(e.target.value)}
              placeholder="unique-device-id"
              className="input"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Name (Optional)
            </label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="My Device"
              className="input"
            />
          </div>

          {deviceType === 'wifi_pineapple' && (
            <>
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  Host/IP Address
                </label>
                <input
                  type="text"
                  value={config.host || ''}
                  onChange={(e) => setConfig({ ...config, host: e.target.value })}
                  placeholder="172.16.42.1"
                  className="input"
                  required
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-300 mb-2">
                  API Key (Optional)
                </label>
                <input
                  type="password"
                  value={config.api_key || ''}
                  onChange={(e) => setConfig({ ...config, api_key: e.target.value })}
                  placeholder="API Key"
                  className="input"
                />
              </div>
            </>
          )}

          {deviceType === 'yard_stick_one' && (
            <div>
              <label className="block text-sm font-medium text-gray-300 mb-2">
                Serial Port (Optional)
              </label>
              <input
                type="text"
                value={config.serial_port || ''}
                onChange={(e) => setConfig({ ...config, serial_port: e.target.value })}
                placeholder="/dev/ttyUSB0 or COM3"
                className="input"
              />
              <p className="text-xs text-gray-400 mt-1">
                Leave empty for auto-detection
              </p>
            </div>
          )}

          {error && (
            <div className="p-3 bg-red-900 border border-red-700 rounded-lg">
              <p className="text-sm text-red-200">{error}</p>
            </div>
          )}

          <div className="flex space-x-3 pt-4">
            <button type="button" onClick={onClose} className="flex-1 btn-secondary">
              Cancel
            </button>
            <button type="submit" disabled={loading} className="flex-1 btn-primary">
              {loading ? 'Adding...' : 'Add Device'}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
