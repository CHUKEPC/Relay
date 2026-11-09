import type { KV } from '@shared/types'
import { fragmentIndex, joinUrl, splitUrl } from '@shared/url'

export { joinUrl, splitUrl }

/** When the URL bar is edited, derive the new query while preserving any
 *  previously-disabled params. */
export function mergeQueryFromUrl(prev: KV[], full: string): { base: string; query: KV[] } {
  const { base, query } = splitUrl(full)
  const parsedKeys = new Set(query.map((q) => q.key))
  const preservedDisabled = prev.filter((q) => !q.enabled && q.key && !parsedKeys.has(q.key))
  return { base, query: [...query, ...preservedDisabled] }
}

/** Detect `:name` path variables in a URL path. */
export function detectPathVars(url: string): string[] {
  const hash = fragmentIndex(url)
  const base = (hash >= 0 ? url.slice(0, hash) : url).split('?')[0]
  const matches = base.match(/:([A-Za-z_][A-Za-z0-9_]*)/g) ?? []
  return [...new Set(matches.map((s) => s.slice(1)))]
}
