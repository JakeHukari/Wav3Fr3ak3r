import { useState } from 'react'
import { Play, Square, Download } from 'lucide-react'
import { scanApi } from '../services/api'
import type { ScanConfig, ScanResult } from '../types/device'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts'

interface ScanPanelProps {
  deviceId: string
  results: ScanResult[]
}

export default function ScanPanel({ deviceId, results }: ScanPanelProps) {
  const [scanning, setScanning] = useState(false)
  const [config, setConfig] = useState<ScanConfig>({
    device_id: deviceId,
    start_freq: 2400,
    end_freq: 2500,
    step: 1,
    dwell_time: 0.1,
  })

  const handleStartScan = async () => {
    try {
      setScanning(true)
      await scanApi.startScan(deviceId, config)
    } catch (error) {
      console.error('Error starting scan:', error)
      setScanning(false)
    }
  }

  const handleStopScan = async () => {
    try {
      await scanApi.stopScan(deviceId)
      setScanning(false)
    } catch (error) {
      console.error('Error stopping scan:', error)
    }
  }

  const handleExport = () => {
    const csv = ['Frequency (MHz),Signal Strength (dBm),Timestamp']
    results.forEach((result) => {
      csv.push(`${result.frequency},${result.signal_strength},${result.timestamp}`)
    })
    const blob = new Blob([csv.join('\n')], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `scan_results_${deviceId}_${Date.now()}.csv`
    a.click()
  }

  // Prepare chart data
  const chartData = results
    .sort((a, b) => a.frequency - b.frequency)
    .map((result) => ({
      frequency: result.frequency,
      strength: result.signal_strength,
    }))

  return (
    <div className="space-y-6">
      {/* Scan Configuration */}
      <div className="card">
        <h3 className="text-xl font-semibold text-white mb-4">Frequency Scan Configuration</h3>

        <div className="grid grid-cols-2 gap-4 mb-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Start Frequency (MHz)
            </label>
            <input
              type="number"
              value={config.start_freq}
              onChange={(e) => setConfig({ ...config, start_freq: parseFloat(e.target.value) })}
              className="input"
              disabled={scanning}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              End Frequency (MHz)
            </label>
            <input
              type="number"
              value={config.end_freq}
              onChange={(e) => setConfig({ ...config, end_freq: parseFloat(e.target.value) })}
              className="input"
              disabled={scanning}
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">Step (MHz)</label>
            <input
              type="number"
              value={config.step}
              onChange={(e) => setConfig({ ...config, step: parseFloat(e.target.value) })}
              className="input"
              disabled={scanning}
              step="0.1"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Dwell Time (s)
            </label>
            <input
              type="number"
              value={config.dwell_time}
              onChange={(e) => setConfig({ ...config, dwell_time: parseFloat(e.target.value) })}
              className="input"
              disabled={scanning}
              step="0.1"
            />
          </div>
        </div>

        <div className="flex space-x-2">
          {!scanning ? (
            <button onClick={handleStartScan} className="btn-primary flex items-center space-x-2">
              <Play className="w-4 h-4" />
              <span>Start Scan</span>
            </button>
          ) : (
            <button onClick={handleStopScan} className="btn-danger flex items-center space-x-2">
              <Square className="w-4 h-4" />
              <span>Stop Scan</span>
            </button>
          )}
          <button
            onClick={handleExport}
            disabled={results.length === 0}
            className="btn-secondary flex items-center space-x-2"
          >
            <Download className="w-4 h-4" />
            <span>Export CSV</span>
          </button>
        </div>
      </div>

      {/* Scan Results Visualization */}
      {results.length > 0 && (
        <div className="card">
          <h3 className="text-xl font-semibold text-white mb-4">
            Scan Results ({results.length} signals detected)
          </h3>

          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
                <XAxis
                  dataKey="frequency"
                  stroke="#9CA3AF"
                  label={{ value: 'Frequency (MHz)', position: 'insideBottom', offset: -5 }}
                />
                <YAxis
                  stroke="#9CA3AF"
                  label={{ value: 'Signal Strength (dBm)', angle: -90, position: 'insideLeft' }}
                />
                <Tooltip
                  contentStyle={{ backgroundColor: '#1F2937', border: '1px solid #374151' }}
                  labelStyle={{ color: '#F3F4F6' }}
                />
                <Line type="monotone" dataKey="strength" stroke="#3B82F6" strokeWidth={2} dot={false} />
              </LineChart>
            </ResponsiveContainer>
          </div>
        </div>
      )}

      {/* Results Table */}
      {results.length > 0 && (
        <div className="card">
          <h3 className="text-xl font-semibold text-white mb-4">Detected Signals</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs uppercase bg-gray-700 text-gray-300">
                <tr>
                  <th className="px-6 py-3">Frequency (MHz)</th>
                  <th className="px-6 py-3">Signal Strength (dBm)</th>
                  <th className="px-6 py-3">Timestamp</th>
                  <th className="px-6 py-3">Metadata</th>
                </tr>
              </thead>
              <tbody>
                {results.slice(0, 50).map((result, index) => (
                  <tr key={index} className="bg-gray-800 border-b border-gray-700">
                    <td className="px-6 py-4 font-medium text-white">{result.frequency.toFixed(2)}</td>
                    <td className="px-6 py-4 text-gray-300">{result.signal_strength.toFixed(2)}</td>
                    <td className="px-6 py-4 text-gray-300">
                      {new Date(result.timestamp).toLocaleTimeString()}
                    </td>
                    <td className="px-6 py-4 text-gray-300">
                      {Object.keys(result.metadata).length > 0
                        ? JSON.stringify(result.metadata)
                        : '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {results.length > 50 && (
              <p className="text-sm text-gray-400 mt-2 text-center">
                Showing 50 of {results.length} results
              </p>
            )}
          </div>
        </div>
      )}
    </div>
  )
}
