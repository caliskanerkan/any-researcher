import { useCallback, useRef, useState } from 'react'
import { streamResearch } from '../api/research'
import type { Platform, PlatformResult, PlatformState } from '../types/research'

const ALL_PLATFORMS: Platform[] = ['mercari', 'yahoo', 'amazon', 'reddit', 'youtube']

export function useResearch() {
  const [isStreaming, setIsStreaming] = useState(false)
  const [platforms, setPlatforms] = useState<Record<Platform, PlatformState>>(
    Object.fromEntries(ALL_PLATFORMS.map((p) => [p, { status: 'idle' }])) as Record<
      Platform,
      PlatformState
    >,
  )
  const cleanupRef = useRef<(() => void) | null>(null)

  const search = useCallback((query: string, selectedPlatforms: Platform[]) => {
    // Cancel any in-flight stream
    cleanupRef.current?.()

    // Reset state
    setPlatforms((prev) => {
      const next = { ...prev }
      for (const p of ALL_PLATFORMS) {
        next[p] = selectedPlatforms.includes(p) ? { status: 'loading' } : { status: 'idle' }
      }
      return next
    })
    setIsStreaming(true)

    const cleanup = streamResearch(
      query,
      selectedPlatforms,
      (result: PlatformResult) => {
        setPlatforms((prev) => ({
          ...prev,
          [result.platform]: { status: result.status, result },
        }))
      },
      () => setIsStreaming(false),
      () => setIsStreaming(false),
    )
    cleanupRef.current = cleanup
  }, [])

  const cancel = useCallback(() => {
    cleanupRef.current?.()
    setIsStreaming(false)
  }, [])

  return { isStreaming, platforms, search, cancel }
}
