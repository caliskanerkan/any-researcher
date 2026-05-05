export type Platform = 'mercari' | 'yahoo' | 'amazon' | 'reddit' | 'youtube'

export interface SearchRequest {
  query: string
  platforms: Platform[]
}

export interface ResearchItem {
  id: string
  title: string
  url: string
  price_jpy?: number
  original_price_jpy?: number
  condition?: string
  description?: string
  image_url?: string
  seller?: string
  availability?: string
  rating?: number
  review_count?: number
  score?: number
  subreddit?: string
  duration?: number
  metadata: Record<string, unknown>
}

export interface PlatformResult {
  platform: Platform
  status: 'ok' | 'error' | 'timeout' | 'captcha_blocked'
  cached: boolean
  query: string
  items: ResearchItem[]
  error?: string
}

export type PlatformStatus = 'idle' | 'loading' | 'ok' | 'error' | 'timeout' | 'captcha_blocked'

export interface PlatformState {
  status: PlatformStatus
  result?: PlatformResult
}
