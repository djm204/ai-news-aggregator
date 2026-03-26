import type { SourceCategory } from '../../types/article'

interface BadgeProps {
  category: SourceCategory
  label: string
}

export function Badge({ category, label }: BadgeProps) {
  return (
    <span className={`badge badge-${category}`}>
      {label}
    </span>
  )
}

export function PaywallBadge() {
  return (
    <span className="badge badge-paywall" aria-label="Paid content">
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
        <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
        <path d="M7 11V7a5 5 0 0 1 10 0v4" />
      </svg>
      Paid
    </span>
  )
}

interface ScoreBadgeProps {
  score: number
}

export function ScoreBadge({ score }: ScoreBadgeProps) {
  return (
    <span className="badge badge-score" aria-label={`${score} points`}>
      {score} pts
    </span>
  )
}
