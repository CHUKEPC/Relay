import { describe, expect, it } from 'vitest'
import { fragmentIndex, joinUrl, splitUrl } from './url'

const on = (key: string, value: string) => ({ key, value, enabled: true })

describe('splitUrl / joinUrl', () => {
  it('moves the query out and back', () => {
    const { base, query } = splitUrl('https://a.io/x?b=1&c=')
    expect(base).toBe('https://a.io/x')
    expect(query).toEqual([on('b', '1'), on('c', '')])
    expect(joinUrl(base, query)).toBe('https://a.io/x?b=1&c=')
  })

  it('keeps a repeated key repeated', () => {
    const url = 'https://a.io/x?tag=1&tag=2'
    const { base, query } = splitUrl(url)
    expect(query).toEqual([on('tag', '1'), on('tag', '2')])
    expect(joinUrl(base, query)).toBe(url)
  })

  it('keeps the fragment, after the query, out of the last value', () => {
    const url = 'https://a.io/x?b=1#part'
    const { base, query } = splitUrl(url)
    expect(base).toBe('https://a.io/x#part')
    expect(query).toEqual([on('b', '1')])
    expect(joinUrl(base, query)).toBe(url)
  })

  it('reads a ? inside the fragment as part of the fragment', () => {
    const url = 'https://a.io/x#a?b=1'
    expect(splitUrl(url)).toEqual({ base: url, query: [] })
  })

  it('does not take a # inside a variable for a fragment', () => {
    expect(fragmentIndex('{{a#b}}/x')).toBe(-1)
    expect(fragmentIndex('{{a}}/x#y')).toBe(7)
  })

  it('leaves disabled and empty rows out of the displayed URL', () => {
    expect(joinUrl('https://a.io', [on('a', '1'), { key: 'b', value: '2', enabled: false }, on('', 'x')])).toBe('https://a.io?a=1')
  })
})
