import type {
  Auth,
  RequestModel,
  RequestSettings,
  RequestSpec,
  ScriptRunResult,
  StoredCookie,
  TabModel,
  VariableDef,
  VariableScope
} from '@shared/types'
import { makeId } from '@shared/id'
import { useTabs } from '../store/tabs'
import { useCollections } from '../store/collections'
import { useEnvironments } from '../store/environments'
import { useSettings } from '../store/settings'
import { useResponse } from '../store/response'
import { useHistory } from '../store/history'
import { useConsole } from '../store/console'
import { useUi } from '../store/ui'
import { buildRequestSpec } from './request-spec'
import { TOOL_LABEL, type TerminalTool } from '@shared/terminal-command'
import { tr, trf } from './i18n'
import { disableSslVerification, isCertificateError, sslVerificationOn } from './tls-hint'

/** Short, readable body preview for the console log. */
function consoleBodyPreview(body: RequestModel['body']): string | undefined {
  switch (body.type) {
    case 'raw':
      return body.text || undefined
    case 'graphql':
      return body.query || undefined
    case 'urlencoded':
      return body.items
        .filter((i) => i.enabled && i.key)
        .map((i) => `${i.key}=${i.value}`)
        .join('&')
    case 'formdata':
      return body.items
        .filter((i) => i.enabled && i.key)
        .map((i) => `${i.key}=${i.type === 'file' ? `<file ${i.fileName ?? ''}>` : i.value}`)
        .join('\n')
    case 'binary':
      return body.fileName ? `<binary ${body.fileName}>` : '<binary>'
    default:
      return undefined
  }
}

/** Effective proxy mode, tolerating documents written before `mode` existed. */
export function proxyMode(proxy: { mode?: 'off' | 'system' | 'custom'; enabled?: boolean } | null | undefined): 'off' | 'system' | 'custom' {
  if (!proxy) return 'off'
  if (proxy.mode) return proxy.mode
  return proxy.enabled ? 'custom' : 'off'
}

export function settingsToRequestSettings(): RequestSettings {
  const s = useSettings.getState().settings
  return {
    timeoutMs: s.requestTimeoutMs,
    followRedirects: s.followRedirects,
    maxRedirects: s.maxRedirects,
    rejectUnauthorized: s.rejectUnauthorized,
    // Global network config threaded to the engine (proxy, CA bundle, per-host certs).
    // 'system' is resolved to a concrete proxy in main, so it is passed through.
    proxy: proxyMode(s.proxy) === 'off' ? null : s.proxy,
    clientCerts: s.clientCerts ?? [],
    caPath: s.caPath || undefined,
    allowH2: s.http2 === true
  }
}

function applyVarUpdates(existing: VariableDef[], updates: Record<string, string | null>): VariableDef[] {
  const out = existing.map((v) => ({ ...v }))
  for (const [key, value] of Object.entries(updates)) {
    const idx = out.findIndex((v) => v.key === key)
    if (value === null) {
      if (idx >= 0) out.splice(idx, 1)
    } else if (idx >= 0) {
      out[idx].value = value
    } else {
      out.push({ key, value, enabled: true })
    }
  }
  return out
}

export function persistVarUpdates(envUpdates: Record<string, string | null>, globalUpdates: Record<string, string | null>): void {
  const envStore = useEnvironments.getState()
  const active = envStore.activeEnv()
  if (Object.keys(envUpdates).length) {
    if (active) envStore.setEnvVars(active.id, applyVarUpdates(active.variables, envUpdates))
    // Postman drops these too, but it says so: without the warning a script
    // "works", the variable never appears, and the request goes out unresolved.
    else {
      useUi
        .getState()
        .showToast(
          trf('pm.environment.set проигнорирован: окружение не выбрано ({names})', { names: Object.keys(envUpdates).join(', ') }),
          'error'
        )
    }
  }
  if (Object.keys(globalUpdates).length) {
    envStore.setGlobalVars(applyVarUpdates(envStore.globals.variables, globalUpdates))
  }
}

/** Hostname of a URL (lowercased), or '' if it can't be parsed. */
function hostOf(url: string): string {
  try {
    return new URL(url).hostname.toLowerCase()
  } catch {
    return ''
  }
}

/** True if `cookieDomain` (dot-stripped) is `host` or a suffix of it. */
function cookieDomainMatches(host: string, cookieDomain: string): boolean {
  const d = cookieDomain.replace(/^\./, '').toLowerCase()
  if (!host || !d) return false
  return host === d || host.endsWith(`.${d}`)
}

/** Fetch the persistent jar and keep only cookies matching `url`'s host, for
 *  the pm.cookies (read) snapshot passed into a script run. */
export async function cookieSnapshotFor(url: string): Promise<StoredCookie[]> {
  const host = hostOf(url)
  if (!host) return []
  try {
    const all = await window.api.cookiesGet()
    return all.filter((c) => c && c.domain && cookieDomainMatches(host, c.domain))
  } catch {
    return []
  }
}

/** Apply a script's collection-variable + cookie mutations back to their stores. */
export function applyScriptSideEffects(savedRequestId: string | null, result: ScriptRunResult): void {
  if (result.collectionUpdates && Object.keys(result.collectionUpdates).length) {
    useCollections.getState().applyCollectionVarUpdates(savedRequestId, result.collectionUpdates)
  }
  const cu = result.cookieUpdates
  if (cu) {
    for (const c of cu.set ?? []) void window.api.cookiesSet(c)
    for (const r of cu.remove ?? []) void window.api.cookiesDelete(r)
  }
}

/** Merge a pre-request script's requestPatch into the working request. */
function applyRequestPatch(req: RequestModel, patch: ScriptRunResult['requestPatch']): RequestModel {
  if (!patch) return req
  return {
    ...req,
    url: patch.url ?? req.url,
    method: patch.method ?? req.method,
    headers: patch.headers ?? req.headers
  }
}

/**
 * Ordered pre-request script bodies for a request: ancestor collection/folder
 * scripts top-down (root first), then the request's own. Empty bodies dropped.
 */
function preScriptBodies(workingReq: RequestModel, savedRequestId: string | null): string[] {
  const out: string[] = []
  for (const a of useCollections.getState().ancestorScriptsFor(savedRequestId)) {
    if (a.preRequestScript?.trim()) out.push(a.preRequestScript)
  }
  if (workingReq.preRequestScript?.trim()) out.push(workingReq.preRequestScript)
  return out
}

/** Ordered test script bodies: ancestor scripts top-down, then the own one. */
function testScriptBodies(workingReq: RequestModel, savedRequestId: string | null): string[] {
  const out: string[] = []
  for (const a of useCollections.getState().ancestorScriptsFor(savedRequestId)) {
    if (a.testScript?.trim()) out.push(a.testScript)
  }
  if (workingReq.testScript?.trim()) out.push(workingReq.testScript)
  return out
}

/** Resolve a tab by id, defaulting to the active one (split-screen panes pass ids). */
function tabFor(tabId?: string): TabModel | null {
  const s = useTabs.getState()
  if (!tabId) return s.activeTab()
  return s.doc.tabs.find((t) => t.id === tabId) ?? null
}

/** Run a tab's request end-to-end (pre-request script → send → tests → history); defaults to the active tab. */
/**
 * The engine refreshed an OAuth 2.0 token on a 401. Store it where the auth came
 * from — the request itself, or the folder/collection it inherits from — so the
 * next send uses it instead of refreshing again. A token field that holds a
 * {{variable}} is left alone: overwriting the reference with a literal would
 * quietly disconnect it from the environment.
 */
function keepRefreshedToken(tabId: string, savedRequestId: string | null, fresh: { accessToken: string; refreshToken?: string }): void {
  const tab = useTabs.getState().doc.tabs.find((t) => t.id === tabId)
  if (!tab) return
  const patchOf = (a: Extract<Auth, { type: 'oauth2' }>): Extract<Auth, { type: 'oauth2' }> | null => {
    if (a.accessToken.includes('{{') || (fresh.refreshToken && a.refreshToken?.includes('{{'))) return null
    return { ...a, accessToken: fresh.accessToken, ...(fresh.refreshToken ? { refreshToken: fresh.refreshToken } : {}) }
  }
  const own = tab.request.auth
  if (own.type === 'oauth2') {
    const next = patchOf(own)
    if (next) useTabs.getState().patchTab(tabId, { auth: next })
    return
  }
  if (own.type !== 'inherit' || !savedRequestId) return
  const collections = useCollections.getState()
  const found = collections.locate(savedRequestId)
  if (!found) return
  for (let i = found.ancestors.length - 1; i >= 0; i--) {
    const holder = found.ancestors[i]
    const a = holder.auth
    if (!a || a.type === 'inherit') continue
    if (a.type === 'oauth2') {
      const next = patchOf(a)
      if (next) collections.updateFolderMeta(holder.id, { auth: next })
    }
    return
  }
}

/**
 * Run the pre-request scripts of a tab's request: collection/folder scripts
 * top-down, then its own. Returns the request as the scripts left it and the
 * pm.variables they set (Postman's local scope), which resolve the request.
 */
async function runPreRequestScripts(tab: TabModel, settings: RequestSpec['settings']): Promise<{ request: RequestModel; locals: Record<string, string> }> {
  let workingReq: RequestModel = structuredClone(tab.request)
  // Carried from one script to the next.
  let locals: Record<string, string> = {}

  for (const code of preScriptBodies(workingReq, tab.savedRequestId)) {
    try {
      const envStore = useEnvironments.getState()
      const result = await window.api.runScript({
        phase: 'pre-request',
        code,
        request: workingReq,
        environment: envStore.envScope(),
        globals: envStore.globalScope(),
        collection: useCollections.getState().collectionScopeFor(tab.savedRequestId),
        local: locals,
        cookies: await cookieSnapshotFor(workingReq.url),
        url: workingReq.url,
        // pm.sendRequest goes through the same engine, so it needs the same
        // TLS / CA / proxy / client-cert choices as the request itself.
        settings
      })
      persistVarUpdates(result.environmentUpdates, result.globalUpdates)
      applyScriptSideEffects(tab.savedRequestId, result)
      if (result.localVariables) locals = result.localVariables
      // Pre-request scripts have no results pane — surface a failure so it isn't
      // silently dropped (e.g. a sandbox timeout that skipped an auth header).
      // A certificate refusal inside pm.sendRequest usually reaches the result
      // only as the callback's follow-up TypeError, with the real cause in a
      // logged line — so both are checked, and the fix is offered in place.
      const certRefused = [result.error, ...(result.logs ?? []).map((l) => l.message)].some(isCertificateError)
      if (certRefused && sslVerificationOn()) {
        useUi
          .getState()
          .showToast(tr('Pre-request скрипт: сервер прислал сертификат, которому нет доверия (самоподписанный или корпоративный)'), 'error', {
            label: tr('Отключить проверку SSL'),
            run: disableSslVerification
          })
      } else if (result.error) {
        useUi.getState().showToast(trf('Pre-request скрипт: {error}', { error: result.error }), 'error')
      }
      workingReq = applyRequestPatch(workingReq, result.requestPatch)
    } catch (err) {
      console.error('pre-request script failed', err)
    }
  }
  return { request: workingReq, locals }
}

export async function sendActiveRequest(tabId?: string): Promise<void> {
  const tab = tabFor(tabId)
  if (!tab) return

  const collections = useCollections.getState()
  const settings = settingsToRequestSettings()

  // 1) pre-request scripts (P1)
  const pre = await runPreRequestScripts(tab, settings)
  const workingReq: RequestModel = pre.request
  // pm.variables set by the scripts of this send: used to resolve the request
  // and seen by the tests.
  let locals = pre.locals

  // 2) build the resolved spec (scopes recomputed post-script)
  const scope: VariableScope = {
    local: locals,
    collection: useCollections.getState().collectionScopeFor(tab.savedRequestId),
    environment: useEnvironments.getState().envScope(),
    global: useEnvironments.getState().globalScope()
  }
  const inheritedAuth = collections.inheritedAuthFor(tab.savedRequestId)

  // 3) send
  const requestId = makeId('rq')
  useResponse.getState().setLoading(tab.id, requestId)

  let spec: RequestSpec
  try {
    const built = buildRequestSpec(workingReq, scope, settings, inheritedAuth)
    spec = built.spec
    // A request is still sent with the tokens literal (as Postman does), but
    // silence here is what turns a failed pre-request script into a mysterious
    // 400 echoing `%7B%7Btoken%7D%7D` back at the user.
    if (built.unresolved.length) {
      useUi
        .getState()
        .showToast(
          trf('Не удалось подставить переменные: {names}', { names: built.unresolved.map((n) => `{{${n}}}`).join(', ') }),
          'error'
        )
    }
  } catch (err) {
    // Never leave the tab stuck on "loading" — surface a structured build error.
    const message = err instanceof Error ? err.message : String(err)
    useResponse.getState().setResult(tab.id, requestId, {
      ok: false,
      status: 0,
      statusText: '',
      headers: [],
      cookies: [],
      body: { contentType: '', isBinary: false, sizeBytes: 0 },
      timings: { startedAt: Date.now(), totalMs: 0 },
      redirects: [],
      finalUrl: workingReq.url,
      error: { kind: 'unknown', message: `Failed to build request: ${message}` }
    })
    return
  }

  const result = await window.api.sendRequest(spec, { requestId })

  // Log every completed send to the Console (Postman-style request log).
  useConsole.getState().add({
    method: spec.method,
    // finalUrl is what actually went out: params from the table merged in, and
    // any redirect followed. spec.url alone hid the whole query string.
    url: result.finalUrl || spec.url,
    status: result.status,
    ok: result.ok,
    timeMs: result.timings.totalMs,
    sizeBytes: result.body.sizeBytes,
    requestHeaders: spec.headers.filter((h) => h.enabled && h.key).map((h) => [h.key, h.value] as [string, string]),
    responseHeaders: result.headers,
    requestBody: consoleBodyPreview(spec.body),
    responseBody: result.body.text,
    error: result.error?.message
  })

  useResponse.getState().setResult(tab.id, requestId, result)
  if (result.refreshedAuth) keepRefreshedToken(tab.id, tab.savedRequestId, result.refreshedAuth)

  // If a newer request superseded this tab while we awaited, stop here — don't add
  // a phantom history entry, mutate variables, or run tests for a hidden response.
  if (useResponse.getState().get(tab.id).requestId !== requestId) return

  // 4) history
  useHistory.getState().add(
    {
      id: makeId('hist'),
      method: spec.method,
      url: spec.url,
      status: result.status,
      ok: result.ok,
      timeMs: result.timings.totalMs,
      sizeBytes: result.body.sizeBytes,
      at: Date.now(),
      request: structuredClone(workingReq)
    },
    useSettings.getState().settings.maxHistory
  )

  // 5) test scripts (P1): collection/folder scripts top-down, then own. Results
  // (tests + logs) accumulate across all scripts; the last visualizer wins.
  const testBodies = testScriptBodies(workingReq, tab.savedRequestId)
  if (testBodies.length) {
    const allTests: ScriptRunResult['tests'] = []
    const allLogs: ScriptRunResult['logs'] = []
    let visualizer: ScriptRunResult['visualizer'] = null
    const cookies = await cookieSnapshotFor(workingReq.url)
    for (const code of testBodies) {
      try {
        const scriptRes = await window.api.runScript({
          phase: 'test',
          code,
          request: workingReq,
          response: result,
          environment: useEnvironments.getState().envScope(),
          globals: useEnvironments.getState().globalScope(),
          collection: useCollections.getState().collectionScopeFor(tab.savedRequestId),
          local: locals,
          cookies,
          url: workingReq.url,
          settings
        })
        persistVarUpdates(scriptRes.environmentUpdates, scriptRes.globalUpdates)
        applyScriptSideEffects(tab.savedRequestId, scriptRes)
        if (scriptRes.localVariables) locals = scriptRes.localVariables
        allTests.push(...scriptRes.tests)
        allLogs.push(...scriptRes.logs)
        if (scriptRes.visualizer) visualizer = scriptRes.visualizer
      } catch (err) {
        console.error('test script failed', err)
      }
    }
    useResponse.getState().setTests(tab.id, requestId, allTests, allLogs, visualizer)
  } else {
    useResponse.getState().setTests(tab.id, requestId, [], [], null)
  }
}

/** Variable scope for a tab (defaults to active) — used by hover-resolution + AI context. */
export function currentScope(tabId?: string): VariableScope {
  const tab = tabFor(tabId)
  const collections = useCollections.getState()
  const envStore = useEnvironments.getState()
  return {
    collection: collections.collectionScopeFor(tab?.savedRequestId ?? null),
    environment: envStore.envScope(),
    global: envStore.globalScope()
  }
}

/** Literal values of secret-flagged variables (collection + env + globals), to redact from AI context. */
export function currentSecretValues(tabId?: string): string[] {
  const envStore = useEnvironments.getState()
  const active = envStore.activeEnv()
  const tab = tabFor(tabId)
  const collectionSecrets = useCollections.getState().collectionSecretValues(tab?.savedRequestId ?? null)
  const envGlobalSecrets = [...(active?.variables ?? []), ...envStore.globals.variables]
    .filter((v) => v.secret && v.enabled)
    .map((v) => v.value)
  return [...envGlobalSecrets, ...collectionSecrets]
}

/**
 * «Send to terminal»: resolve the tab's request exactly as a send would
 * (pre-request scripts, variables, inherited auth, network settings, jar
 * cookies) and let the main process run it with `tool` in a terminal window. A
 * token a script fetched is in the command. Tests need the response, which
 * stays in the terminal; it says so before the output.
 */
export async function sendToTerminal(tool: TerminalTool, tabId?: string): Promise<void> {
  const tab = tabFor(tabId)
  if (!tab) return
  if (!tab.request.url.trim()) {
    useUi.getState().showToast(tr('Укажите адрес запроса'), 'error')
    return
  }
  const settings = settingsToRequestSettings()
  if (preScriptBodies(tab.request, tab.savedRequestId).length) useUi.getState().showToast(tr('Выполняется pre-request скрипт…'))
  const { request: req, locals } = await runPreRequestScripts(tab, settings)

  // After the scripts: they may have just set what the request refers to.
  const scope: VariableScope = {
    local: locals,
    collection: useCollections.getState().collectionScopeFor(tab.savedRequestId),
    environment: useEnvironments.getState().envScope(),
    global: useEnvironments.getState().globalScope()
  }
  const built = buildRequestSpec(req, scope, settings, useCollections.getState().inheritedAuthFor(tab.savedRequestId))
  const spec = built.spec
  const notes: string[] = []
  if (built.unresolved.length) notes.push(trf('Не найдены переменные: {names} — они уйдут как есть.', { names: built.unresolved.join(', ') }))
  if (testScriptBodies(req, tab.savedRequestId).length) notes.push(tr('Тесты (post-response) не выполняются.'))

  // The engine sends matching jar cookies; so does the terminal, unless the
  // request sets its own Cookie header.
  if (!spec.headers.some((h) => h.enabled && h.key.toLowerCase() === 'cookie')) {
    const now = Date.now()
    const jar = (await cookieSnapshotFor(spec.url)).filter((c) => !c.expires || Date.parse(c.expires) > now)
    if (jar.length) {
      spec.headers = [...spec.headers, { key: 'Cookie', value: jar.map((c) => `${c.key}=${c.value}`).join('; '), enabled: true }]
      notes.push(trf('Добавлены cookie из хранилища Relay: {n}.', { n: jar.length }))
    }
  }

  try {
    const res = await window.api.terminalRun(tool, spec, notes)
    if (res.ok) useUi.getState().showToast(trf('Запрос открыт в терминале ({tool})', { tool: TOOL_LABEL[tool] }))
    else useUi.getState().showToast(trf('Не удалось открыть терминал: {error}', { error: res.error }), 'error')
  } catch (err) {
    useUi.getState().showToast(trf('Не удалось открыть терминал: {error}', { error: (err as Error).message }), 'error')
  }
}
