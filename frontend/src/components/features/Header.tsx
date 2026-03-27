import { useCallback, useEffect, useState } from 'react'

interface HeaderProps {
  onSearch: (query: string) => void
  onRefresh: () => void
  loading?: boolean
}

export function Header({ onSearch, onRefresh, loading }: HeaderProps) {
  const [theme, setTheme] = useState<'light' | 'dark'>(() => {
    if (typeof window === 'undefined') return 'light'
    return document.documentElement.getAttribute('data-theme') as 'light' | 'dark' || 'light'
  })
  const [searchValue, setSearchValue] = useState('')

  const toggleTheme = useCallback(() => {
    const next = theme === 'light' ? 'dark' : 'light'
    setTheme(next)
    document.documentElement.setAttribute('data-theme', next)
  }, [theme])

  useEffect(() => {
    const timer = setTimeout(() => {
      onSearch(searchValue)
    }, 300)
    return () => clearTimeout(timer)
  }, [searchValue, onSearch])

  return (
    <header className="header" role="banner">
      <div className="header-inner">
        <h1 className="header-title">AI News</h1>
        <input
          type="search"
          className="search-input"
          placeholder="Search articles..."
          value={searchValue}
          onChange={(e) => setSearchValue(e.target.value)}
          aria-label="Search articles"
        />
        <button
          className="refresh-btn"
          onClick={onRefresh}
          disabled={loading}
          aria-label="Refresh articles"
        >
          <svg
            className={`refresh-icon${loading ? ' refresh-spinning' : ''}`}
            width="20"
            height="20"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
            aria-hidden="true"
          >
            <polyline points="23 4 23 10 17 10" />
            <polyline points="1 20 1 14 7 14" />
            <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" />
          </svg>
        </button>
        <button
          className="theme-toggle"
          onClick={toggleTheme}
          aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} mode`}
        >
          {theme === 'light' ? '\u{1F319}' : '\u{2600}\u{FE0F}'}
        </button>
      </div>
    </header>
  )
}
