import { useCallback, useState } from 'react'
import type { SourceCategory } from '../types/article'
import { useArticles } from '../hooks/useArticles'
import { useReadArticles } from '../hooks/useReadArticles'
import { Header } from '../components/features/Header'
import { SourceFilter } from '../components/features/SourceFilter'
import { ArticleList } from '../components/features/ArticleList'

export function Feed() {
  const [category, setCategory] = useState<SourceCategory | null>(null)
  const [query, setQuery] = useState('')
  const { isRead, markAsRead } = useReadArticles()

  const { articles, loading, error, refresh } = useArticles({
    category: category ?? undefined,
    query: query || undefined,
  })

  const handleSearch = useCallback((q: string) => {
    setQuery(q)
  }, [])

  return (
    <>
      <a href="#main-content" className="skip-link">
        Skip to content
      </a>
      <Header onSearch={handleSearch} onRefresh={refresh} loading={loading} />
      <SourceFilter
        activeCategory={category}
        onCategoryChange={setCategory}
      />
      <main id="main-content" className="container">
        <ArticleList
          articles={articles}
          loading={loading}
          error={error}
          isRead={isRead}
          onRead={markAsRead}
        />
      </main>
    </>
  )
}
