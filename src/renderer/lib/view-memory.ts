import { useLayoutEffect, type RefObject } from 'react'

/**
 * Scroll positions of views that are rebuilt when their tab is shown again
 * (the response body, the request body editor…). Switching tabs remounts them;
 * this keeps where each one was left, so coming back to a tab finds it as it
 * was instead of at the top.
 *
 * In memory only, keyed by `<tabId>:<view>`; a closed tab's keys are dropped.
 */
export interface ScrollPos {
  top: number
  left: number
}

const positions = new Map<string, ScrollPos>()
/** Plenty for every view of a large session; the oldest keys go first. */
const MAX_KEYS = 400

export function rememberScroll(key: string, pos: ScrollPos): void {
  if (positions.has(key)) positions.delete(key)
  positions.set(key, pos)
  if (positions.size > MAX_KEYS) positions.delete(positions.keys().next().value as string)
}

export function recallScroll(key: string): ScrollPos | null {
  return positions.get(key) ?? null
}

/** Drop everything remembered for a tab (it was closed). */
export function forgetViews(tabId: string): void {
  const prefix = `${tabId}:`
  for (const key of [...positions.keys()]) if (key.startsWith(prefix)) positions.delete(key)
}

/* ---------------------------------------------------------- long URL field */

const FIELD_STORE = 'relay.fieldScroll'
/** Plenty for a long history of requests; the oldest keys go first. */
const MAX_FIELDS = 300
/** The field was left at its very end: it stays there even if the window gets narrower. */
export const FIELD_AT_END = -1

let fields: Map<string, number> | null = null
let saveTimer: ReturnType<typeof setTimeout> | null = null

function fieldMap(): Map<string, number> {
  if (fields) return fields
  fields = new Map()
  try {
    const saved = JSON.parse(localStorage.getItem(FIELD_STORE) ?? '[]') as [string, number][]
    if (Array.isArray(saved)) for (const [k, v] of saved) if (typeof k === 'string' && typeof v === 'number') fields.set(k, v)
  } catch {
    // Nothing usable stored: every field starts at its beginning.
  }
  window.addEventListener('beforeunload', flushFields)
  return fields
}

function flushFields(): void {
  if (saveTimer) clearTimeout(saveTimer)
  saveTimer = null
  try {
    localStorage.setItem(FIELD_STORE, JSON.stringify([...(fields ?? [])]))
  } catch {
    // Storage full or blocked: the position just won't outlive this run.
  }
}

/** Where a field was left: the first of `keys` that has a position (0 = its start). */
export function recallFieldScroll(keys: string[]): number {
  const map = fieldMap()
  for (const key of keys) {
    const left = map.get(key)
    if (left !== undefined) return left
  }
  return 0
}

/**
 * Remember where a field is, in pixels or FIELD_AT_END. Kept across restarts:
 * unlike a view's scroll it is state of the request, and a closed request opens
 * again in a new tab, which is why a field has several keys.
 */
export function rememberFieldScroll(keys: string[], left: number): void {
  const map = fieldMap()
  for (const key of keys) {
    map.delete(key)
    if (left !== 0) map.set(key, left)
  }
  while (map.size > MAX_FIELDS) map.delete(map.keys().next().value as string)
  if (!saveTimer) saveTimer = setTimeout(flushFields, 400)
}

/**
 * Keep a scrolling element's position under `key`: restored when the element
 * mounts (or the key changes), saved as it scrolls. A null key does nothing.
 */
export function useRememberedScroll(ref: RefObject<HTMLElement>, key: string | null): void {
  useLayoutEffect(() => {
    const el = ref.current
    if (!el || !key) return
    const pos = recallScroll(key)
    el.scrollTop = pos?.top ?? 0
    el.scrollLeft = pos?.left ?? 0
    const onScroll = (): void => rememberScroll(key, { top: el.scrollTop, left: el.scrollLeft })
    el.addEventListener('scroll', onScroll, { passive: true })
    return () => el.removeEventListener('scroll', onScroll)
  }, [ref, key])
}
