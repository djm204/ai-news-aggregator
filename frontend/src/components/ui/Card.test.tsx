import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { Card } from './Card'
import type { Article } from '../../types/article'

const mockArticle: Article = {
  id: 'test-123',
  title: 'AI Breakthrough in Protein Folding',
  url: 'https://example.com/article',
  source: 'Test Source',
  source_category: 'research',
  is_paywalled: false,
  published_at: new Date().toISOString(),
  summary: 'Researchers have achieved a significant breakthrough.',
  image_url: null,
  score: null,
}

describe('Card', () => {
  it('renders article title', () => {
    render(<Card article={mockArticle} />)
    expect(screen.getByText('AI Breakthrough in Protein Folding')).toBeInTheDocument()
  })

  it('renders source badge', () => {
    render(<Card article={mockArticle} />)
    expect(screen.getByText('Test Source')).toBeInTheDocument()
  })

  it('links to original article', () => {
    render(<Card article={mockArticle} />)
    const link = screen.getByRole('link')
    expect(link).toHaveAttribute('href', 'https://example.com/article')
    expect(link).toHaveAttribute('target', '_blank')
    expect(link).toHaveAttribute('rel', 'noopener noreferrer')
  })

  it('renders summary', () => {
    render(<Card article={mockArticle} />)
    expect(screen.getByText('Researchers have achieved a significant breakthrough.')).toBeInTheDocument()
  })

  it('shows paywall badge for paid articles', () => {
    const paidArticle: Article = { ...mockArticle, is_paywalled: true }
    render(<Card article={paidArticle} />)
    expect(screen.getByText('Paid')).toBeInTheDocument()
  })

  it('does not show paywall badge for free articles', () => {
    render(<Card article={mockArticle} />)
    expect(screen.queryByText('Paid')).not.toBeInTheDocument()
  })

  it('shows score when present', () => {
    const scoredArticle: Article = { ...mockArticle, score: 42 }
    render(<Card article={scoredArticle} />)
    expect(screen.getByText('42 pts')).toBeInTheDocument()
  })

  it('shows read badge when marked as read', () => {
    render(<Card article={mockArticle} isRead={true} />)
    expect(screen.getByText('Read')).toBeInTheDocument()
    const link = screen.getByRole('link')
    expect(link.className).toContain('card-read')
  })

  it('does not show read badge for unread articles', () => {
    render(<Card article={mockArticle} isRead={false} />)
    expect(screen.queryByText('Read')).not.toBeInTheDocument()
  })

  it('calls onRead when clicked', () => {
    const onRead = vi.fn()
    render(<Card article={mockArticle} onRead={onRead} />)
    screen.getByRole('link').click()
    expect(onRead).toHaveBeenCalledWith('test-123')
  })
})
