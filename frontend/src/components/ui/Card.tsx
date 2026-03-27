import type { Article } from '../../types/article'
import { formatRelativeTime } from '../../lib/time'
import { Badge, PaywallBadge, ScoreBadge } from './Badge'

interface CardProps {
  article: Article
  isRead?: boolean
  onRead?: (id: string) => void
}

export function Card({ article, isRead = false, onRead }: CardProps) {
  const handleClick = () => {
    onRead?.(article.id)
  }

  return (
    <a
      href={article.url}
      target="_blank"
      rel="noopener noreferrer"
      className={`card${isRead ? ' card-read' : ''}`}
      aria-label={`${article.title} — ${article.source}${article.is_paywalled ? ' (paid)' : ''}${isRead ? ' (read)' : ''}`}
      onClick={handleClick}
    >
      <div className="card-body">
        <div className="card-meta">
          <Badge category={article.source_category} label={article.source} />
          {article.is_paywalled && <PaywallBadge />}
          {article.score != null && article.score > 0 && (
            <ScoreBadge score={article.score} />
          )}
          {isRead && <span className="badge badge-read">Read</span>}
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
