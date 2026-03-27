const STAGE_COLORS = {
  'Applied/Confirmation': 'bg-blue-100 text-blue-800',
  'Assessment': 'bg-yellow-100 text-yellow-800',
  'Interview': 'bg-purple-100 text-purple-800',
  'Offer': 'bg-green-100 text-green-800',
  'Rejection': 'bg-red-100 text-red-800',
  'Follow-up/Recruiter Outreach': 'bg-indigo-100 text-indigo-800',
  'Other': 'bg-gray-100 text-gray-800',
  'Not Job Related': 'bg-gray-100 text-gray-500',
}

export default function StatusBadge({ stage }) {
  const colorClass = STAGE_COLORS[stage] || 'bg-gray-100 text-gray-800'
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${colorClass}`}>
      {stage}
    </span>
  )
}
