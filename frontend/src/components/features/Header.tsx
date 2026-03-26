import { useCallback, useEffect, useState } from 'react'

interface HeaderProps {
  onSearch: (query: string) => void
}

export function Header({ onSearch }: HeaderProps) {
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
