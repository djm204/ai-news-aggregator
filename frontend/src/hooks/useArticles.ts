import { useCallback, useEffect, useRef, useState } from 'react'
import type { Article } from '../types/article'
import { fetchArticles, refreshArticles } from '../lib/api'

interface UseArticlesOptions {
  source?: string
  category?: string
  query?: string
  pollInterval?: number
}

interface UseArticlesResult {
  articles: Article[]
  total: number
  sources: string[]
  loading: boolean
  error: string | null
  refresh: () => void
}

export function useArticles(options: UseArticlesOptions = {}): UseArticlesResult {
  const { source, category, query, pollInterval = 60000 } = options
  const [articles, setArticles] = useState<Article[]>([])
  const [total, setTotal] = useState(0)
  const [sources, setSources] = useState<string[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null)

  const load = useCallback(async (showLoading = false) => {
    if (showLoading) setLoading(true)
    try {
      const data = await fetchArticles({ source, category, q: query })
      setArticles(data.articles)
      setTotal(data.total)
      setSources(data.sources)
      setError(null)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load articles')
    } finally {
      setLoading(false)
    }
  }, [source, category, query])

  const refresh = useCallback(async () => {
    setLoading(true)
    try {
      await refreshArticles()
    } catch {
      // Backend refresh failed — still try to load cached data
    }
    await load(false)
    setLoading(false)
  }, [load])

  useEffect(() => {
    setLoading(true)
    load(false)

    intervalRef.current = setInterval(() => load(false), pollInterval)
    return () => {
      if (intervalRef.current) clearInterval(intervalRef.current)
    }
  }, [load, pollInterval])

  return { articles, total, sources, loading, error, refresh }
}
