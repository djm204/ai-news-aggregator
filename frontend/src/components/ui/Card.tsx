import type { Article } from '../../types/article'
import { formatRelativeTime } from '../../lib/time'
import { Badge, PaywallBadge, ScoreBadge } from './Badge'

interface CardProps {
  article: Article
}

export function Card({ article }: CardProps) {
  return (
    <a
      href={article.url}
      target="_blank"
      rel="noopener noreferrer"
      className="card"
      aria-label={`${article.title} — ${article.source}${article.is_paywalled ? ' (paid)' : ''}`}
    >
      <div className="card-body">
        <div className="card-meta">
          <Badge category={article.source_category} label={article.source} />
          {article.is_paywalled && <PaywallBadge />}
          {article.score != null && article.score > 0 && (
            <ScoreBadge score={article.score} />
          )}
          <span className="card-time">
            {formatRelativeTime(article.published_at)}
          </span>
        </div>
        <h2 className="card-title">{article.title}</h2>
        {article.summary && (
          <p className="card-summary">{article.summary}</p>
        )}
      </div>
    </a>
  )
}
