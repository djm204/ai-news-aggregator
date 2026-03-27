import type { ArticlesResponse, SourceInfo } from '../types/article'

interface FetchArticlesParams {
  source?: string
  category?: string
  q?: string
  limit?: number
  offset?: number
}

export async function fetchArticles(params: FetchArticlesParams = {}): Promise<ArticlesResponse> {
  const searchParams = new URLSearchParams()
  if (params.source) searchParams.set('source', params.source)
  if (params.category) searchParams.set('category', params.category)
  if (params.q) searchParams.set('q', params.q)
  if (params.limit) searchParams.set('limit', String(params.limit))
  if (params.offset) searchParams.set('offset', String(params.offset))

  const query = searchParams.toString()
  const url = `/api/articles${query ? `?${query}` : ''}`
  const response = await fetch(url)

  if (!response.ok) {
    throw new Error(`Failed to fetch articles: ${response.status}`)
  }

  return response.json()
}

export async function refreshArticles(): Promise<void> {
  const response = await fetch('/api/refresh', { method: 'POST' })
  if (!response.ok) {
    throw new Error(`Failed to refresh: ${response.status}`)
  }
}

export async function fetchSources(): Promise<SourceInfo[]> {
  const response = await fetch('/api/sources')
  if (!response.ok) {
    throw new Error(`Failed to fetch sources: ${response.status}`)
  }
  return response.json()
}
