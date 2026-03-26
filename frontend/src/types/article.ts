export type SourceCategory = 'news' | 'blog' | 'research' | 'community'

export interface Article {
  id: string
  title: string
  url: string
  source: string
  source_category: SourceCategory
  is_paywalled: boolean
  published_at: string | null
  summary: string
  image_url: string | null
  score: number | null
}

export interface ArticlesResponse {
  articles: Article[]
  total: number
  sources: string[]
  last_updated: string | null
}

export interface SourceInfo {
  name: string
  category: string
  is_paywalled: boolean
}
