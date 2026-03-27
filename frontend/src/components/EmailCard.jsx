import StatusBadge from './StatusBadge'

export default function EmailCard({ email }) {
  return (
    <div className="bg-white rounded-lg shadow p-4 border border-gray-200">
      <div className="flex items-start justify-between">
        <div className="flex-1 min-w-0">
          <h3 className="text-sm font-semibold text-gray-900 truncate">{email.subject}</h3>
          <p className="text-xs text-gray-500 mt-1">From: {email.sender}</p>
          {email.date && (
            <p className="text-xs text-gray-400 mt-0.5">{new Date(email.date).toLocaleString()}</p>
          )}
        </div>
        <div className="ml-3 flex-shrink-0">
          <StatusBadge stage={email.classified_stage || 'Unprocessed'} />
        </div>
      </div>
      <p className="mt-2 text-sm text-gray-600 line-clamp-3">{email.body_preview}</p>
      {email.classification_result && (
        <div className="mt-2 flex items-center gap-2 text-xs text-gray-500">
          <span>Company: <strong>{email.classification_result.company}</strong></span>
          <span>Role: <strong>{email.classification_result.role}</strong></span>
          <span>Confidence: <strong>{email.classification_result.confidence}%</strong></span>
        </div>
      )}
    </div>
  )
}
