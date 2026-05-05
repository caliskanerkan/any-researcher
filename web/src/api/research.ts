import type { Platform, PlatformResult } from '../types/research'

const baseURL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

/**
 * Open an SSE stream for a research query.
 * Calls onResult for each platform event as it arrives.
 * Returns a cleanup function to close the connection.
 */
export function streamResearch(
  query: string,
  platforms: Platform[],
  onResult: (result: PlatformResult) => void,
  onDone: () => void,
  onError: (err: Event) => void,
): () => void {
  const params = new URLSearchParams({
    q: query,
    platforms: platforms.join(','),
  })
  const url = `${baseURL}/research/stream?${params}`
  const es = new EventSource(url)

  es.onmessage = (event) => {
    try {
      const data: PlatformResult = JSON.parse(event.data)
      onResult(data)
    } catch {
      // malformed event — ignore
    }
  }

  es.onerror = (err) => {
    es.close()
    onError(err)
    onDone()
  }

  // Backend sends a final "done" event to signal stream end
  es.addEventListener('done', () => {
    es.close()
    onDone()
  })

  return () => es.close()
}
