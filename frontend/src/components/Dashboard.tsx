import { useEffect, useState } from 'react'
import { Plus, RefreshCw, Radio, Activity } from 'lucide-react'
import DeviceCard from './DeviceCard'
import ScanPanel from './ScanPanel'
import AddDeviceModal from './AddDeviceModal'
import { deviceApi, scanApi, createWebSocket } from '../services/api'
import { useDeviceStore } from '../stores/deviceStore'
import type { DeviceInfo } from '../types/device'

export default function Dashboard() {
  const {
    devices,
    setDevices,
    selectedDevice,
    setSelectedDevice,
    scanResults,
    setScanResults,
  } = useDeviceStore()

  const [showAddModal, setShowAddModal] = useState(false)
  const [loading, setLoading] = useState(false)
  const [ws, setWs] = useState<WebSocket | null>(null)

  // Fetch devices on mount
  useEffect(() => {
    fetchDevices()
    setupWebSocket()

    return () => {
      if (ws) {
        ws.close()
      }
    }
  }, [])

  // Fetch scan results when device is selected
  useEffect(() => {
    if (selectedDevice) {
      fetchScanResults(selectedDevice)
      const interval = setInterval(() => {
        fetchScanResults(selectedDevice)
      }, 2000) // Poll every 2 seconds

      return () => clearInterval(interval)
    }
  }, [selectedDevice])

  const setupWebSocket = () => {
    const socket = createWebSocket((data) => {
      if (data.type === 'device_update') {
        setDevices(data.data)
      } else if (data.type === 'scan_results' && data.device_id === selectedDevice) {
        setScanResults(data.device_id, data.results)
      }
    })
    setWs(socket)
  }

  const fetchDevices = async () => {
    try {
      const data = await deviceApi.listDevices()
      setDevices(data)
    } catch (error) {
      console.error('Error fetching devices:', error)
    }
  }

  const fetchScanResults = async (deviceId: string) => {
    try {
      const results = await scanApi.getScanResults(deviceId)
      setScanResults(deviceId, results)
    } catch (error) {
      console.error('Error fetching scan results:', error)
    }
  }

  const handleAutoDiscover = async () => {
    setLoading(true)
    try {
      await deviceApi.autoDiscover()
      await fetchDevices()
    } catch (error) {
      console.error('Error auto-discovering devices:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleRefresh = async () => {
    setLoading(true)
    try {
      await fetchDevices()
    } catch (error) {
      console.error('Error refreshing devices:', error)
    } finally {
      setLoading(false)
    }
  }

  const selectedDeviceInfo = devices.find((d) => d.device_id === selectedDevice)

  return (
    <div className="min-h-screen bg-gray-900">
      {/* Header */}
      <header className="bg-gray-800 border-b border-gray-700 shadow-lg">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <Radio className="w-8 h-8 text-primary-500" />
              <h1 className="text-3xl font-bold text-white">Wav3Fr3ak3r</h1>
              <span className="badge-info">v1.0.0</span>
            </div>
            <div className="flex items-center space-x-3">
              <button
                onClick={handleAutoDiscover}
                disabled={loading}
                className="btn-secondary flex items-center space-x-2"
              >
                <Radio className="w-4 h-4" />
                <span>Auto-Discover</span>
              </button>
              <button
                onClick={handleRefresh}
                disabled={loading}
                className="btn-secondary flex items-center space-x-2"
              >
                <RefreshCw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
                <span>Refresh</span>
              </button>
              <button
                onClick={() => setShowAddModal(true)}
                className="btn-primary flex items-center space-x-2"
              >
                <Plus className="w-4 h-4" />
                <span>Add Device</span>
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Devices Column */}
          <div className="lg:col-span-1 space-y-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-2xl font-bold text-white">Devices</h2>
              <span className="badge-info">{devices.length} devices</span>
            </div>

            {devices.length === 0 ? (
              <div className="card text-center py-12">
                <Radio className="w-16 h-16 text-gray-600 mx-auto mb-4" />
                <h3 className="text-xl font-semibold text-gray-400 mb-2">No Devices</h3>
                <p className="text-gray-500 mb-4">
                  Add a device manually or use auto-discover
                </p>
                <button onClick={() => setShowAddModal(true)} className="btn-primary">
                  Add Your First Device
                </button>
              </div>
            ) : (
              <div className="space-y-4">
                {devices.map((device) => (
                  <DeviceCard
                    key={device.device_id}
                    device={device}
                    onDeviceUpdate={fetchDevices}
                    onSelect={() => setSelectedDevice(device.device_id)}
                  />
                ))}
              </div>
            )}
          </div>

          {/* Main Panel */}
          <div className="lg:col-span-2">
            {selectedDevice && selectedDeviceInfo ? (
              <>
                <div className="mb-6">
                  <h2 className="text-2xl font-bold text-white mb-2">
                    {selectedDeviceInfo.name}
                  </h2>
                  <p className="text-gray-400">
                    Control and monitor your device operations
                  </p>
                </div>
                <ScanPanel
                  deviceId={selectedDevice}
                  results={scanResults[selectedDevice] || []}
                />
              </>
            ) : (
              <div className="card text-center py-24">
                <Activity className="w-20 h-20 text-gray-600 mx-auto mb-4" />
                <h3 className="text-2xl font-semibold text-gray-400 mb-2">
                  Select a Device
                </h3>
                <p className="text-gray-500">
                  Choose a device from the left to start scanning and monitoring
                </p>
              </div>
            )}
          </div>
        </div>
      </main>

      {/* Add Device Modal */}
      <AddDeviceModal
        isOpen={showAddModal}
        onClose={() => setShowAddModal(false)}
        onDeviceAdded={() => {
          setShowAddModal(false)
          fetchDevices()
        }}
      />
    </div>
  )
}
