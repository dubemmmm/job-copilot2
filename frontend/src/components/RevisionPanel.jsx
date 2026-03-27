export default function RevisionPanel({ revision }) {
  if (!revision) return null

  return (
    <div className="space-y-6">
      {/* Alignment Summary */}
      <div className="bg-white rounded-lg shadow p-4">
        <h3 className="text-sm font-semibold text-gray-900 mb-2">Alignment Summary</h3>
        <p className="text-sm text-gray-700">{revision.alignment_summary}</p>
      </div>

      {/* Keywords */}
      <div className="grid grid-cols-2 gap-4">
        <div className="bg-white rounded-lg shadow p-4">
          <h3 className="text-sm font-semibold text-green-700 mb-2">Matched Keywords</h3>
          <div className="flex flex-wrap gap-1">
            {revision.matched_keywords?.map((kw, i) => (
              <span key={i} className="inline-block bg-green-100 text-green-800 text-xs px-2 py-0.5 rounded">
                {kw}
              </span>
            ))}
          </div>
        </div>
        <div className="bg-white rounded-lg shadow p-4">
          <h3 className="text-sm font-semibold text-red-700 mb-2">Missing Keywords</h3>
          <div className="flex flex-wrap gap-1">
            {revision.missing_keywords?.map((kw, i) => (
              <span key={i} className="inline-block bg-red-100 text-red-800 text-xs px-2 py-0.5 rounded">
                {kw}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Bullet Revisions */}
      <div className="bg-white rounded-lg shadow p-4">
        <h3 className="text-sm font-semibold text-gray-900 mb-3">Suggested Bullet Revisions</h3>
        <div className="space-y-4">
          {revision.bullet_revisions?.map((rev, i) => (
            <div key={i} className="border-l-4 border-indigo-400 pl-3">
              <p className="text-xs text-gray-500 mb-1">Original:</p>
              <p className="text-sm text-gray-600 line-through">{rev.original}</p>
              <p className="text-xs text-gray-500 mt-2 mb-1">Revised:</p>
              <p className="text-sm text-gray-900 font-medium">{rev.revised}</p>
              <p className="text-xs text-indigo-600 mt-1">{rev.explanation}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Next Step */}
      <div className="bg-indigo-50 rounded-lg p-4">
        <h3 className="text-sm font-semibold text-indigo-900 mb-1">Recommended Next Step</h3>
        <p className="text-sm text-indigo-700">{revision.recommended_next_step}</p>
      </div>
    </div>
  )
}
