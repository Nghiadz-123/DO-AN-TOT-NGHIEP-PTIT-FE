export default function CountBadge({ count, label = 'mới' }) {
  if (!count) return null
  return (
    <span className="count-badge" aria-label={`${count} ${label}`}>
      {count > 99 ? '99+' : count}
    </span>
  )
}
