import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { ArticleList } from './ArticleList'
import type { Article } from '../../types/article'

const mockArticles: Article[] = [
  {
    id: '1',
    title: 'First Article',
    url: 'https://example.com/1',
    source: 'Source A',
    source_category: 'news',
    is_paywalled: false,
    published_at: new Date().toISOString(),
    summary: 'Summary one',
    image_url: null,
    score: null,
  },
  {
    id: '2',
    title: 'Second Article',
    url: 'https://example.com/2',
    source: 'Source B',
    source_category: 'blog',
    is_paywalled: true,
    published_at: new Date().toISOString(),
    summary: 'Summary two',
    image_url: null,
    score: 10,
  },
]

describe('ArticleList', () => {
  it('renders loading spinner when loading with no articles', () => {
    render(<ArticleList articles={[]} loading={true} error={null} />)
    expect(screen.getByRole('status')).toBeInTheDocument()
  })

  it('renders error message', () => {
    render(<ArticleList articles={[]} loading={false} error="Something went wrong" />)
    expect(screen.getByText('Something went wrong')).toBeInTheDocument()
  })

  it('renders empty state', () => {
    render(<ArticleList articles={[]} loading={false} error={null} />)
    expect(screen.getByText('No articles found.')).toBeInTheDocument()
  })

  it('renders article cards', () => {
    render(<ArticleList articles={mockArticles} loading={false} error={null} />)
    expect(screen.getByText('First Article')).toBeInTheDocument()
    expect(screen.getByText('Second Article')).toBeInTheDocument()
  })

  it('marks paid articles with paywall badge', () => {
    render(<ArticleList articles={mockArticles} loading={false} error={null} />)
    expect(screen.getByText('Paid')).toBeInTheDocument()
  })
})
