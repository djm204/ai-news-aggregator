import type { Article } from '../../types/article'
import { Card } from '../ui/Card'
import { Spinner } from '../ui/Spinner'

interface ArticleListProps {
  articles: Article[]
  loading: boolean
  error: string | null
}

export function ArticleList({ articles, loading, error }: ArticleListProps) {
  if (loading && articles.length === 0) {
    return <Spinner />
  }

  if (error) {
    return (
      <div className="error-message" role="alert">
        <p>{error}</p>
      </div>
    )
  }

  if (articles.length === 0) {
    return (
      <div className="empty-state">
        <p>No articles found.</p>
      </div>
    )
  }

  return (
    <div className="article-grid" role="feed" aria-label="AI news articles">
      {articles.map((article) => (
        <Card key={article.id} article={article} />
      ))}
    </div>
  )
}
