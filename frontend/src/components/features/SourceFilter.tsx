import type { SourceCategory } from '../../types/article'

interface SourceFilterProps {
  activeCategory: SourceCategory | null
  onCategoryChange: (category: SourceCategory | null) => void
}

const CATEGORIES: { value: SourceCategory; label: string }[] = [
  { value: 'news', label: 'News' },
  { value: 'blog', label: 'Blogs' },
  { value: 'research', label: 'Research' },
  { value: 'community', label: 'Community' },
]

export function SourceFilter({ activeCategory, onCategoryChange }: SourceFilterProps) {
  return (
    <nav className="filter-bar" role="navigation" aria-label="Filter by category">
      <button
        className="filter-chip"
        aria-pressed={activeCategory === null}
        onClick={() => onCategoryChange(null)}
      >
        All
      </button>
      {CATEGORIES.map((cat) => (
        <button
          key={cat.value}
          className="filter-chip"
          aria-pressed={activeCategory === cat.value}
          onClick={() => onCategoryChange(
            activeCategory === cat.value ? null : cat.value
          )}
        >
          {cat.label}
        </button>
      ))}
    </nav>
  )
}
