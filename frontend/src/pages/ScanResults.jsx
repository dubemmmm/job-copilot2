import { useState, useEffect } from 'react'
import EmailCard from '../components/EmailCard'
import { runScan, getRecentEmails } from '../api/client'

export default function ScanResults() {
  const [emails, setEmails] = useState([])
  const [loading, setLoading] = useState(true)
  const [scanning, setScanning] = useState(false)
  const [scanResult, setScanResult] = useState(null)

  const fetchEmails = async () => {
    setLoading(true)
    try {
      const res = await getRecentEmails()
      setEmails(res.data)
    } catch (err) {
      console.error('Failed to fetch emails:', err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { fetchEmails() }, [])

  const handleScan = async () => {
    setScanning(true)
    setScanResult(null)
    try {
      const res = await runScan()
      setScanResult(res.data.result)
      await fetchEmails()
    } catch (err) {
      console.error('Scan failed:', err)
      setScanResult({ error: err.message })
    } finally {
      setScanning(false)
    }
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Email Scanner</h1>
        <button
          onClick={handleScan}
          disabled={scanning}
          className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50 text-sm font-medium"
        >
          {scanning ? 'Scanning...' : 'Run Scan Now'}
        </button>
      </div>

      {scanResult && (
        <div className="mb-6 bg-green-50 border border-green-200 rounded-lg p-4">
          <p className="text-sm text-green-800">
            Scan complete: {scanResult.emails_fetched} emails fetched,{' '}
            {scanResult.classified} classified, {scanResult.tracked?.created || 0} new applications tracked.
          </p>
        </div>
      )}

      {loading ? (
        <div className="text-center py-12 text-gray-500">Loading...</div>
      ) : (
        <div className="space-y-3">
          {emails.length === 0 ? (
            <div className="text-center py-12 text-gray-500">
              No emails found. Run a scan to fetch job-related emails.
            </div>
          ) : (
            emails.map((email) => <EmailCard key={email.id} email={email} />)
          )}
        </div>
      )}
    </div>
  )
}
