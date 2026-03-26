import { describe, it, expect, vi, afterEach } from 'vitest'
import { formatRelativeTime } from './time'

describe('formatRelativeTime', () => {
  afterEach(() => {
    vi.useRealTimers()
  })

  it('returns empty string for null', () => {
    expect(formatRelativeTime(null)).toBe('')
  })

  it('returns "just now" for recent timestamps', () => {
    const now = new Date()
    expect(formatRelativeTime(now.toISOString())).toBe('just now')
  })

  it('returns minutes ago', () => {
    vi.useFakeTimers()
    const base = new Date('2026-03-25T12:00:00Z')
    vi.setSystemTime(base)

    const fiveMinAgo = new Date('2026-03-25T11:55:00Z')
    expect(formatRelativeTime(fiveMinAgo.toISOString())).toBe('5m ago')
    vi.useRealTimers()
  })

  it('returns hours ago', () => {
    vi.useFakeTimers()
    const base = new Date('2026-03-25T12:00:00Z')
    vi.setSystemTime(base)

    const threeHoursAgo = new Date('2026-03-25T09:00:00Z')
    expect(formatRelativeTime(threeHoursAgo.toISOString())).toBe('3h ago')
    vi.useRealTimers()
  })

  it('returns days ago', () => {
    vi.useFakeTimers()
    const base = new Date('2026-03-25T12:00:00Z')
    vi.setSystemTime(base)

    const twoDaysAgo = new Date('2026-03-23T12:00:00Z')
    expect(formatRelativeTime(twoDaysAgo.toISOString())).toBe('2d ago')
    vi.useRealTimers()
  })

  it('returns date for old timestamps', () => {
    vi.useFakeTimers()
    const base = new Date('2026-03-25T12:00:00Z')
    vi.setSystemTime(base)

    const old = new Date('2026-02-01T12:00:00Z')
    const result = formatRelativeTime(old.toISOString())
    expect(result).toContain('Feb')
    vi.useRealTimers()
  })
})
