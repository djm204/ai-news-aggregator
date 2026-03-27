import { useCallback, useEffect, useState } from 'react'

const STORAGE_KEY = 'ai-aggregator-read-articles'
const MAX_STORED_IDS = 500

function loadReadIds(): Set<string> {
  try {
    const stored = localStorage.getItem(STORAGE_KEY)
    if (stored) {
      const ids: string[] = JSON.parse(stored)
      return new Set(ids)
    }
  } catch {
    // Ignore corrupt data
  }
  return new Set()
}

function saveReadIds(ids: Set<string>): void {
  // Keep only the most recent IDs to avoid unbounded growth
  const arr = Array.from(ids).slice(-MAX_STORED_IDS)
  localStorage.setItem(STORAGE_KEY, JSON.stringify(arr))
}

export function useReadArticles() {
  const [readIds, setReadIds] = useState<Set<string>>(loadReadIds)

  useEffect(() => {
    saveReadIds(readIds)
  }, [readIds])

  const markAsRead = useCallback((id: string) => {
    setReadIds((prev) => {
      const next = new Set(prev)
      next.add(id)
      return next
    })
  }, [])

  const isRead = useCallback(
    (id: string) => readIds.has(id),
    [readIds]
  )

  return { isRead, markAsRead }
}
