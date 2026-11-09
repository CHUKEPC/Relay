import type { KV } from './types'

/** Where the `#fragment` of a URL starts (-1: none); a `#` inside `{{…}}` is not one. */
export function fragmentIndex(url: string): number {
  for (let i = 0; i < url.length; i++) {
    if (url.startsWith('{{', i)) {
      const end = url.indexOf('}}', i)
      if (end < 0) return -1
      i = end + 1
    } else if (url[i] === '#') return i
  }
  return -1
}

/**
 * Split a full URL into a base and parsed query params. Values are kept raw
 * (not decoded) so `{{variables}}` survive. A `#fragment` stays on the base: it
 * must not be folded into, and percent-corrupt, the last param's value.
 */
export function splitUrl(full: string): { base: string; query: KV[] } {
  const hash = fragmentIndex(full)
  const noFragment = hash >= 0 ? full.slice(0, hash) : full
  const qi = noFragment.indexOf('?')
  if (qi === -1) return { base: full, query: [] }
  const base = noFragment.slice(0, qi) + (hash >= 0 ? full.slice(hash) : '')
  const query: KV[] = noFragment
    .slice(qi + 1)
    .split('&')
    .filter((p) => p.length > 0)
    .map((pair) => {
      const eq = pair.indexOf('=')
      return eq >= 0 ? { key: pair.slice(0, eq), value: pair.slice(eq + 1), enabled: true } : { key: pair, value: '', enabled: true }
    })
  return { base, query }
}

/**
 * The displayed URL = base + enabled query (raw, no encoding), the query before
 * any `#fragment`. Always emits `key=value` (Postman-style) so an explicit empty
 * value `a=` round-trips instead of collapsing to a bare `a`.
 */
export function joinUrl(base: string, query: KV[]): string {
  const enabled = query.filter((q) => q.enabled && q.key)
  if (!enabled.length) return base
  const hash = fragmentIndex(base)
  const noFragment = hash >= 0 ? base.slice(0, hash) : base
  const sep = noFragment.includes('?') ? '&' : '?'
  return noFragment + sep + enabled.map((q) => `${q.key}=${q.value}`).join('&') + (hash >= 0 ? base.slice(hash) : '')
}
