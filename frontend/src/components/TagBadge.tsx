interface TagBadgeProps {
  label: string
  variant?: 'technical' | 'intent'
}

export function TagBadge({
  label,
  variant = 'technical',
}: TagBadgeProps) {
  return <span className={`tag-badge tag-badge--${variant}`}>{label}</span>
}
