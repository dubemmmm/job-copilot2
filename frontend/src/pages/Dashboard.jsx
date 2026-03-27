import { useState, useEffect } from 'react'
import TrackerTable from '../components/TrackerTable'
import { getApplications, deleteApplication } from '../api/client'

export default function Dashboard() {
  const [applications, setApplications] = useState([])
  const [loading, setLoading] = useState(true)

  const fetchApps = async () => {
    setLoading(true)
    try {
      const res = await getApplications()
      setApplications(res.data)
    } catch (err) {
      console.error('Failed to fetch applications:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchApps() }, [])

  const handleDelete = async (id) => {
    if (!window.confirm('Delete this application?')) return
    try {
      await deleteApplication(id)
      setApplications((prev) => prev.filter((a) => a.id !== id))
    } catch (err) {
      console.error('Failed to delete:', err)
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Application Tracker</h1>
        <button
          onClick={fetchApps}
          className="px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 text-sm font-medium"
        >
          Refresh
        </button>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        {['Applied/Confirmation', 'Interview', 'Offer', 'Rejection'].map((stage) => {
          const count = applications.filter((a) => a.current_stage === stage).length
          return (
            <div key={stage} className="bg-white rounded-lg shadow p-4 text-center">
              <p className="text-2xl font-bold text-gray-900">{count}</p>
              <p className="text-xs text-gray-500 mt-1">{stage}</p>
            </div>
          )
        })}
      </div>

      {loading ? (
        <div className="text-center py-12 text-gray-500">Loading...</div>
      ) : (
        <div className="bg-white rounded-lg shadow">
          <TrackerTable applications={applications} onDelete={handleDelete} />
        </div>
      )}
    </div>
  )
}
