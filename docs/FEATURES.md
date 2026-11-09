# FEATURES.md — feature checklist

*[Русская версия](FEATURES.ru.md)*

Features of the Relay desktop API client, tiered by priority. **P0 must work** in the first build. P1 should be attempted in the same build
and is expected to mostly work. P2 is best-effort / future. Anything requiring a hosted backend
(team sync, cloud workspaces) is **out of scope** — this app is **local-first**.

Legend: `[x]` done · `[~]` partial · `[ ]` not yet. Updated to reflect the implemented build.

---

## P0 — Core (all implemented & verified)

### Request builder
- [x] Method selector: GET, POST, PUT, PATCH, DELETE, HEAD, OPTIONS (+ custom via engine).
- [x] URL bar with `{{variable}}` highlighting and inline hover resolution (source + value).
- [x] Query params editor: key / value / description / enabled checkbox; two-way sync with URL.
- [x] Path variables (`:id` style) auto-detected from the URL and editable.
- [x] Headers editor: key / value / enabled; common-header name autocomplete; the automatic headers
      behind an eye toggle, each one switchable off (1.3.1).
- [x] Body types:
  - [x] none
  - [x] raw with language selector (JSON, Text, XML, HTML, JavaScript) via Monaco; sets Content-Type
  - [x] `x-www-form-urlencoded` (key/value/enabled table)
  - [x] `form-data` (text **and** file fields; file picker)
  - [x] binary (single file upload)
  - [x] GraphQL (query editor + variables editor)
- [x] "Beautify"/format action for JSON/XML bodies.

### Auth
- [x] No Auth
- [x] Bearer Token
- [x] Basic Auth (username/password → base64)
- [x] API Key (add to header or query param)
- [x] Inherit auth from parent collection/folder (walks the tree)
- [x] OAuth 2.0 (token fetch + attach), Digest (best-effort) — see P1

### Sending & response
- [x] Send button; cancel in-flight request.
- [x] Status code + reason, response time (ms), response size (B/KB/MB).
- [x] Response body tabs: **Pretty** (Monaco, JSON/XML/HTML with folding + syntax highlight),
      **Raw**, **Preview** (sandboxed `<iframe>` HTML; rendered image for image responses).
- [x] Pretty viewer via Monaco with folding + in-editor search (Cmd/Ctrl+F).
- [x] Response headers table.
- [x] Response cookies table (parsed from Set-Cookie).
- [x] Copy response; save response to file.
- [x] Graceful errors: DNS/connection/TLS/timeout shown as structured error states, never crash.

### Collections & tabs
- [x] Left sidebar: tree of collections → folders → requests.
- [x] Create / rename (inline) / delete / duplicate collections, folders, requests (context menu).
- [x] Save current request into a collection (Save / Save As with target picker).
- [x] Multiple open requests as **tabs**; dirty/unsaved indicator; reopen on restart.
- [x] Reorder via **drag-and-drop** (native HTML5 DnD: reorder requests/folders within and
      between folders/collections, reorder top-level collections; drop indicators; cycle-safe).

### Variables & environments
- [x] Environments: create / duplicate / delete / rename / select active environment.
- [x] Environment variables and **global** variables (key / value / enabled / secret).
- [x] Variable interpolation `{{var}}` in URL, params, path vars, headers, body, and auth.
- [x] Resolution precedence: collection → environment → global (+ dynamic `{{$...}}`).
- [x] Variable name highlighting; hover shows resolved value & source; unresolved vars flagged.

### History
- [x] Every sent request is logged (method, url, status, time, timestamp).
- [x] Click a history item to restore it into a tab.
- [x] Clear history. Capped to `maxHistory`.

### Persistence & settings
- [x] Collections, environments, globals, history, open tabs, providers, and settings persist to
      disk (atomic JSON in userData) and survive restart.
- [x] Settings screen: theme (light/dark/system), request timeout, SSL verification on/off,
      follow-redirects on/off, max history, word-wrap, AI-context toggle, accent color.
- [x] AI provider settings: add providers from templates (Anthropic, OpenAI, OpenRouter, Ollama,
      LM Studio, custom OpenAI-compatible — nothing is pre-seeded), store API keys **encrypted**
      (safeStorage) or connect local servers without a key, pick default provider/model. The model
      list is fetched live from the provider (`/models`, incl. Anthropic's paginated endpoint) with
      search, refresh and a free-text model id.

### AI assistant (feature pack) — see docs/AI_ASSISTANT.md
- [x] Dockable AI panel with a chat thread.
- [x] Provider + model picker (OpenAI, Anthropic, OpenRouter, custom OpenAI-compatible).
- [x] **Streaming** responses (token-by-token over IPC).
- [x] **Context** about current request, last response, and active environment (secret-masked).
- [x] Core use-cases: explain a response, generate a request, suggest fixes, write a test, convert to code.
- [x] "Apply to request" / "insert" actions for AI-produced HTTP / cURL / test / JSON snippets.

---

## P1 — High value (attempted in this build)

- [x] **Pre-request scripts** and **Tests** in a sandboxed (isolated child-process) `pm.*` runtime:
      `pm.environment`, `pm.globals`, `pm.variables` (incl. `.set/.unset` local scope),
      `pm.collectionVariables`, `pm.iterationData`, `pm.request`, `pm.response`, `pm.cookies`,
      `pm.sendRequest`, `pm.visualizer`, `pm.test`, and a broad `pm.expect` chai surface
      (`.members/.oneOf/.keys/.closeTo/.throw/.nested.property/…`, an unknown word fails the test —
      see 1.3.3) plus `pm.response.to.*` assertions. **Collection- and folder-level**
      pre-request/test scripts run top-down around the request. Results in a Tests tab with console.
- [x] **Import**: Postman Collection v2.1, OpenAPI 3.x **and Swagger 2.0** (JSON **or YAML**),
      **HAR**, **Insomnia v4**, and cURL (paste or file).
- [x] **Export**: collection as Postman v2.1 JSON; full workspace as a portable `.sqlite`.
- [x] **Code generation** (16 targets): cURL, raw HTTP, JavaScript (fetch) and Python (requests) in
      the core; Node, Go, **Java (OkHttp), C# (HttpClient), PHP (cURL), Ruby (Net::HTTP), Swift
      (URLSession), Kotlin (OkHttp), Rust (reqwest), PowerShell, HTTPie, wget** with the
      `codegen-languages` pack (1.2).
- [x] **Paste cURL** into the URL bar to auto-fill the whole request.
- [x] **~50 dynamic variables** (`{{$randomFirstName}}`, `{{$randomEmail}}`, `{{$randomIP}}`,
      `{{$randomDatetime}}`, …) plus `{{$guid}}/{{$timestamp}}/{{$counter}}`.
- [x] **OAuth 2.0**: client_credentials, password, authorization_code (**+ PKCE**), **refresh_token**,
      and **device code** (RFC 8628); client creds via body or HTTP Basic; **auto-refresh on 401**.
- [x] **Digest auth** — full RFC 7616 challenge/response (MD5, SHA-256 and `-sess` variants;
      qop=auth; legacy RFC 2069 fallback). The first request is sent unauthenticated; the engine
      answers the 401 `WWW-Authenticate: Digest` challenge and replays once. Unit-tested against
      the canonical RFC vectors. **Preemptive mode** sends credentials on the first request from a
      known realm/nonce.
- [x] **Cookie manager**: persistent, editable jar in main (per workspace) — auto-captures
      `Set-Cookie` and auto-attaches matching cookies (domain/path/secure/expiry) to requests; a
      Cookie Manager UI (grouped by domain; add/edit/delete; clear-all / clear-by-domain). The
      per-response Cookies table remains.
- [x] Save **response examples** on a request (save the current response as a named example;
      Examples tab to view/restore/delete; restore shows the stored response without sending;
      round-trips to/from Postman v2.1 `item.response[]`).
- [x] **Bulk edit** for params/headers (key:value text mode; `//` disables a row; blank lines
      ignored; lossless two-way, preserving enabled state + descriptions).
- [x] **Extended auth types** (pure `node:crypto`, vector-tested): **JWT Bearer** (HS/RS/PS),
      **OAuth 1.0a** (HMAC-SHA1/256, PLAINTEXT), **AWS Signature v4** (incl. UNSIGNED-PAYLOAD for
      multipart), **Hawk**, **Akamai EdgeGrid**, **ASAP**, and **NTLM** (NTLMv2 with a hand-written
      pure-JS MD4 since OpenSSL 3 drops it; the Type 1/2/3 handshake runs inside the engine on a
      forced single-connection pool, replaying the 401 challenge with the Type 3 message). Token-style
      auth attaches a header; request-bound auth is signed after the body is assembled. **Every listed scheme is
      supported.**
- [x] **Test snippets** — a Snippets panel in the Scripts editor inserts ready `pm.test`/`pm.expect`
      boilerplate (status code, response time, body contains/equals/JSON value, header checks,
      set/get env vars, …).
- [x] **HTTP/2** — optional ALPN negotiation (undici `allowH2`), toggle in Settings → Network.
- [x] **Search** across collections/requests; **command palette** (Cmd/Ctrl+K).
- [x] Keyboard shortcuts (Send = Cmd/Ctrl+Enter, new tab ⌘N, save ⌘S, close tab ⌘W, AI ⌘J, settings ⌘,).
- [x] **AI tool-calling**: assistant can read/modify the current request, set variables, and send the
      request — mutating/sending actions gated by an explicit confirmation dialog (auto-apply toggle in Settings).

---

## P2 — implemented locally (no hosted backend needed)

- [x] Collection **Runner** (N iterations + optional CSV/JSON data file). Each iteration binds one
      data row as the highest-precedence scope and exposes `pm.iterationData`; runs every request
      in order with pre-request/test scripts; live progress; per-request/iteration pass/fail; stop.
      The run list is editable: a collection or folder fills it, the tick boxes decide what runs and
      the arrows set the order, so an arbitrary set of requests — from different collections — can
      be sent as one pass. Opens from a collection's context menu, from the sidebar («Раннер»,
      empty, for hand-picking) or with Ctrl/⌘+Shift+R. «Stop on failure» ends the run at the first
      failed request or test, and the result can be saved as a JSON report.
- [x] **Find & replace across the workspace** (Ctrl/⌘+Shift+F): one pass over every collection,
      environment and global variable — names, URLs, params, headers, bodies (raw, GraphQL, form),
      auth fields, scripts and descriptions. Case, whole-word and regex switches; the search area
      narrows by field group and by scope. Matches come back as a list with context, each with a
      tick box, so a bulk edit (a domain, an API version) lands only where it should. Secret
      variable values never take part. The logic is pure and unit-tested
      (`src/renderer/lib/find-replace.ts`).
- [x] **WebSocket** + **SSE** client (main-process engines over undici; per-connection IPC event
      stream; custom handshake headers; WS send + binary frames as base64; SSE `event/data/id/retry`
      parsing with auto-reconnect + `Last-Event-ID`). Mode switch in the URL bar; messages/events
      panel + composer.
- [x] **Default request headers**: `User-Agent: Relay/<version>`, `Accept: */*` and
      `Accept-Encoding: gzip, deflate, br` are sent unless the user set one of them (an empty value
      drops it). undici sends none of these on its own, so a request used to arrive carrying nothing
      but `Host` — which WAFs, API gateways and several frameworks answer with 400 or 403.
- [x] **Literal braces survive the URL**: the WHATWG parser escapes `{`/`}` to `%7B`/`%7D`, so an
      API taking a literal `{id}` — or a URL still holding an unresolved `{{var}}` — used to reach
      the server mangled. They are sent raw now, as browsers do, and a send whose
      variables did not resolve says so instead of leaving a 400 to explain it.
- [x] **Variable peek** (the eye in the titlebar): what the next request will actually use —
      collection, environment and global variables in precedence order, with shadowed names struck
      through, secrets masked behind a reveal, filter and copy. A token written by a pre-request
      script is visible without opening the environment editor.
- [x] **`{{` autocomplete**: typing two braces in any request field (URL, params,
      headers, auth) or in an editor (body, scripts) opens the list of variables that are actually
      in scope — collection, environment, globals with their current values (secrets masked), then
      the built-in dynamic ones. It narrows as the name is typed, ↑↓ pick, Enter/Tab insert the
      whole `{{name}}`, Esc hides it; accepting inside an existing reference replaces it rather
      than nesting. One name defined in several scopes appears once, attributed to the scope that
      wins. The matching/ranking logic is pure and unit-tested (`src/renderer/lib/var-suggest.ts`),
      and the Monaco provider (`var-completion.ts`) feeds from the same function.
- [x] **pm.sendRequest supports every body mode**: `urlencoded` (list, object or encoded
      string), `raw` with `options.raw.language`, `formdata` (text parts only — a script cannot
      upload a local file) and `graphql`. Only `raw` used to be understood, so the standard
      client_credentials token call went out with an empty body. A failed call's `error` prints as
      its message in the script console instead of `{}`.
- [x] **«Verify SSL certificates» off holds on every hop**: it used to snap back on at a
      cross-origin redirect, so an auth endpoint behind a load balancer still failed with
      «self signed certificate in certificate chain» after the user had switched it off. The switch now
      applies to every hop; credentials are still stripped at an origin change. A certificate error —
      in the response card or from a pre-request script — offers **«Отключить проверку SSL»** in
      place (`src/renderer/lib/tls-hint.ts`).
- [x] **Scripts and plugins actually run in a packaged build**: the sandbox children are the
      Electron binary in `ELECTRON_RUN_AS_NODE` mode, where the built-in `electron` module does not
      exist — and they used to be handed the app's main bundle, whose top-level `require('electron')`
      throws there. It resolves in development (the npm package is on disk), so the failure was
      invisible until the installer: every pre-request/test script and every user plugin died with
      «Script sandbox stopped». The children now run their own electron-free bundle
      (`src/main/sandbox-entry.ts` → `out/main/sandbox.js`).
- [x] **Warm script sandboxes**: forking the Electron binary as Node and loading the bundle costs
      ~500 ms of CPU, and a collection run paid it twice per request (pre-request + test) — which
      pinned a core near 100 % and added half a second per request. A child that finishes a run
      with nothing left in flight is now kept warm (up to two, dropped after two idle minutes) and
      handed to the next script, which starts in single-digit milliseconds. Isolation is unchanged:
      a brand-new `vm` context per run inside a process launched with
      `--disallow-code-generation-from-strings`, and a child whose run timed out, crashed or left a
      `pm.sendRequest` unsettled is killed instead of reused.
- [x] **pm.sendRequest runs on the app's own engine**, not a bare `fetch`: a script that fetches a
      token honours the same TLS strictness, CA bundle, proxy, client certificates and timeout as a
      request sent from the UI, and the async-settle window follows the request timeout instead of a
      flat 3 s. Cookies are still not applied. The `ca` option carries Node's
      default roots along with the user's bundle — setting it replaces the trust store outright,
      which used to break every public host the moment a corporate CA was trusted.
- [x] Response **visualizer**: `pm.visualizer.set(template, data)` rendered with a safe, pure
      template engine inside a locked-down `<iframe sandbox>` (no scripts, no network, strict CSP);
      plus a zero-config auto-table for JSON arrays.
- [x] **Proxy** configuration (undici `ProxyAgent`, proxy auth + no-proxy bypass list) and **client
      TLS certificates** (per-host PEM/PFX + optional CA + passphrase; bytes read only in main).
      Configured in Settings → Network.
- [x] **Workspaces** (local, multiple): each its own isolated collections/environments/globals/
      history/tabs/cookies under a per-workspace dir; titlebar switcher (create/rename/delete/
      switch) with hot-reload on switch. App-level settings, AI providers and secrets are shared.
- [x] **GraphQL** request mode (HTTP POST with a `{query, variables}` body editor) **+ schema
      introspection**: fetch the endpoint's schema, browse a docs panel (types → fields → type), and
      get Monaco autocomplete of root fields/types from the introspected schema.
- [x] **Socket.IO** client (pure-JS `socket.io-client` in main; connect, emit events, listen, with
      bounded reconnection) — a realtime mode with an event + payload composer **and saved message
      templates**.
- [x] **MQTT** client (pure-JS `mqtt.js` in main; connect over mqtt(s)/ws(s), subscribe, publish) —
      a realtime mode with topic subscribe + publish composer, **per-connection QoS (0/1/2) and a
      Last-Will & Testament**, plus saved message templates.
- [x] **gRPC** client (pure-JS `@grpc/grpc-js` + `@grpc/proto-loader`, no native modules): paste or
      upload a `.proto` **or discover services via Server Reflection**, pick a method, edit the request
      message as JSON, set call metadata, **mTLS client certs and a per-call deadline**, and invoke.
      Supports **unary, server-streaming, client-streaming and bidi**; plaintext (h2c) or TLS; results
      stream into a live log (with a Send/Finish composer for client-/bidi-streams).
- [x] **SQLite** backup (optional, pure-WASM `sql.js`, no native modules): export the current
      workspace (collections, environments, globals, history) to a portable `.sqlite` file and import
      it back (Settings → Данные). The file is a real SQLite database with readable columns plus
      lossless `json` columns. NOTE: per CLAUDE.md the **JSON document store remains the canonical
      backend** — SQLite is a backup/interchange format here, NOT a replacement storage engine
      (`better-sqlite3`, a native module, is still intentionally avoided to keep the build green).
- [x] **Split panes (Terminator-style)**: the editor area is a binary split tree
      (`store/panes.ts`). Presets for 1/2/3/4/8 panes, add a pane right/below, close a pane; every
      split has a draggable divider and every pane its own builder/response divider and layout.
      A tab can be shown by only one pane; the tab strip and the active pane stay in sync (click,
      focus or typing inside a pane makes it active). Drag a pane header onto another pane to swap
      (center) or re-split (edges). Keyboard: focus / move / resize by direction, maximize, flip
      the big pane with the neighbouring group — all rebindable in Settings → Горячие клавиши.
- [x] **Detached panes**: any tab can open in its own OS window (Alt+Tab-able, moved/resized with
      the same shortcuts). Windows share data through main (`storage:changed` broadcast); the
      response is handed over on detach/return; realtime/gRPC events route to the owning window.
- [x] **Undo / redo in the request builder** (Ctrl+Z / Ctrl+Shift+Z / Ctrl+Y): per-tab history
      grouped by area (URL, Params, Headers, Body, Auth, Scripts, name/description). Inside a field
      it undoes that area even after focus moved away; with nothing focused it undoes the tab's
      latest change, switches to that sub-tab and highlights it.
- [x] **Narrow panes scroll instead of wrapping**: the request bar, the tab rows, the sub-bars and
      the key/value table keep their natural width and scroll sideways, so nothing — the Send button
      least of all — ends up clipped out of reach when a pane is dragged narrow.

- [x] **Drag a tab or a saved request into the grid**: dropping it on the middle of a pane shows
      it there; dropping it on an edge splits that pane; dropping it on an outer edge of the whole
      grid splits the layout itself (VS Code style). The base app allows up to four panes; the
      «Дополнительные панели» pack raises the ceiling to 16 and unlocks the 8-pane preset.
- [x] **Feature packs** (`plugins/` next to the app, see docs/PLUGINS.md §10): the base app is HTTP
      + GraphQL, six auth schemes, ru/en and four panes. WebSocket, SSE, Socket.IO, MQTT, gRPC, the
      AI assistant, the advanced auth schemes, extra languages and extra panes each live in their own
      folder and can be switched off (or removed from the list) individually. Their UI and their
      renderer chunks are absent until the pack is on.
- [x] **One plugin list** (Settings → Плагины): packs and code plugins share the list, and each row
      is just a name plus **info / remove / enable**, with the description, what it adds, the
      permissions and the folder behind the info button. A single **«Выбрать плагин на компьютере…»**
      opens in the `plugins` folder — where the packs nobody picked during installation wait — and
      accepts a folder or a `.zip` from anywhere on disk; the main process works out whether it is a
      capability pack or a code plugin. A pack that was never added is not listed at all, and
      removing one only takes it out of the list: its folder stays, so it can be added back.
- [x] **UI language** (Settings → Основные): Russian and English ship with the app; German and
      Spanish come from the «Дополнительные языки» pack, and a new language is a JSON file dropped
      into that pack. Translation keys *are* the Russian strings, so an untranslated string degrades
      to correct Russian instead of a raw key. Coverage is verified empirically — the app is driven
      in English and its DOM swept for Cyrillic, including the onboarding tour, the pack names read
      from `plugin.json` and the seeded workspace/request names. Switching language reloads the
      window so module-level label tables follow the change.
- [x] **Update check against GitHub**: releases first, falling back to version tags for a repository
      that has not published a release yet; the result distinguishes "no releases", rate limiting,
      timeout and network failure, and shows the release date and notes.

- [x] **Windows installer**: language selection (ru/en) that also becomes the app's UI language and
      the language of the first-run tour — asked once, and inherited by the elevated instance that
      "for all users" spawns; a page for picking which feature packs start enabled; and, on a real
      uninstall, a prompt offering to delete `%APPDATA%\Relay` — the user's own Roaming folder even
      when the uninstall itself runs per-machine (silent uninstalls keep the data).
- [x] **Network** (Settings → Сеть): proxy off / **system** (Chromium resolves the OS settings and
      PAC) / custom with auth and a bypass list; a **shared CA bundle** on top of the system trust
      store; the SSL-verification switch; per-host client certificates (PEM or PFX); and a
      **connection test** that sends a real request through exactly these settings.
- [x] **Backups** (Settings → Данные): the whole workspace — collections, environments, globals and
      history — exported to **JSON** in the base app, plus **ZIP** (one file per kind) and **SQLite**
      from the «Дополнительные форматы резервных копий» pack. Restore either merges into the current
      workspace or replaces it (two-step confirmation). Secrets are never written into a backup.

- [x] **Send to terminal** (1.2): the «cURL» split button next to «Код» runs the resolved request —
      variables, inherited auth incl. Digest/NTLM and AWS/OAuth 1/Hawk/Akamai signatures, body, jar
      cookies, proxy, CA bundle, SSL switch, redirects, timeout — with curl, HTTPie, wget (macOS/Linux)
      or PowerShell (Windows) in a new terminal window (Windows Terminal/PowerShell, Terminal.app,
      gnome-terminal/konsole/xterm/…). The main process builds the script from the RequestSpec (the
      renderer can't hand it a shell command), quotes for the target syntax (a curl config file, POSIX
      shell, PowerShell), writes it into a private temp folder the script deletes after the run, and
      prints what the terminal run does differently (tests not executed, unresolved variables).
      Code generation gains raw **HTTP** and **wget** targets and «Выполнить в терминале».
- [x] **Variable import** (1.2) into globals, an environment (existing or new) or a collection:
      Postman environment / globals / collection exports, JSON (flat, nested Insomnia-style, or a list of
      entries), `.env` and CSV/TSV/semicolon tables; merge or replace with a preview of what is added
      and updated. Entry points: the «Среды» sidebar head, the variable peek (eye) and every variable
      editor. The general «Импорт» now puts a Postman globals export into the globals.
- [x] **Variable export** (1.2) of globals, an environment or a collection's variables as a Postman
      environment/globals export, flat JSON, `.env` or CSV — each reads back through the import.
      Secret values are written empty unless explicitly included; copy or save with a preview.
      Entry points: the «Среды» sidebar head, an environment's context menu, the variable peek and
      every variable editor.
- [x] **Collection variables editor** (1.2): collection context menu → «Переменные коллекции».
- [x] **Theme pack** (1.2, pack `theme-pack`, capability `themes.extra`): 15 themes — Postman and
      Insomnia (moved out of the core), Dracula, Nord, Tokyo Night, Catppuccin, Gruvbox, Solarized, One
      Dark, Synthwave ’84, Rosé Pine and four originals. Themes are data (`themes.json`, dark and/or
      light variants, colour allowlist); Monaco editors derive their palette from the active theme.
- [x] **Script snippets as a pack** (1.2, `script-snippets`, capability `snippets`): the snippets
      panel is data from `snippets.json`, grouped, with checks for every HTTP method. Upgrading from
      1.1 adds the pack and carries a Postman/Insomnia theme over to the theme pack (one-time migration).
- [x] **Code-generation languages as a pack** (1.2, `codegen-languages`, capability `codegen.extra`):
      «Код» keeps cURL, HTTP, JavaScript and Python; the other 12 targets come with the pack. Existing
      installations get the pack added on upgrade (migration `codegen-1.2`).
- [x] **Resizable editors** (1.2): the request builder fills its pane, so dragging the response divider
      resizes the body, GraphQL and script editors instead of scrolling a fixed 300 px box.
- [x] **Plugin authoring guide** (1.2): `docs/plugin-guide` (EN + RU) with five tested examples,
      linked at the bottom of Settings → Плагины.
- [x] **Local release script** (1.2): `npm run release` builds for the current OS and creates or
      updates the GitHub release through the API — for when GitHub Actions is unavailable.

## 1.3 — Network, layout, verification

### Network and session
- [x] **No automatic update check**: the startup check and its setting are gone; «Проверить сейчас»
      in About is the only way a version check happens.
- [x] **Session hardening**: no DNS prefetch, spellchecker off (it downloads dictionaries), every
      permission request (camera, location, notifications…) declined except the clipboard. The CSP
      (verified to apply to the `file://` page) keeps external images/scripts/connections out,
      including the HTML response preview.
- [x] Main-window reload/crash closes the realtime and gRPC connections it owned.

### Layout and look
- [x] **Low-power mode** (Settings → General, replaces «Экономить видеопамять»; a 1.2 value
      migrates): after a restart — no GPU, software compositing, Chromium low-end-device mode, no
      animations/shadows/blur, and a plain textarea editor instead of Monaco (Monaco is never loaded)
      with the same `{{` autocomplete. Every feature keeps working.
- [x] **Dockable sidebar**: left / right / bottom by dragging its header to an edge (the edges light
      up; a drop anywhere else changes nothing), floating by the button in its header. Docked at the
      bottom it lays out in three columns. Size and position persist.
- [x] **Movable request and response** inside each pane: the response by its status bar, the request
      by the grip left of its name; top / bottom / left / right, the other part takes the opposite
      side. Floating response by button. 1.2 layouts migrate.
- [x] **Swap instead of push**: moving the sidebar onto the edge a response occupies (or the other
      way round) swaps their places.
- [x] **Aligned seams**: the request header, the sidebar head and the response status bar share one
      height, and the vertical divider between request and response is drawn.
- [x] **Drop files to import**: collections (Postman, Insomnia, OpenAPI/Swagger, HAR, cURL), Postman
      environments/globals, `.env`/CSV variables and Relay themes dropped from the file manager are
      recognized per file; a dropped file can no longer navigate the window away.
- [x] **Command palette**: actions are listed before requests.
- [x] **User themes**: Settings → Appearance → My themes → Load theme… reads one JSON file (a theme,
      a list, or a pack's `themes.json`), same colour allowlist as packs; stored app-level.
      Authoring guide: `docs/THEMES.md` (EN) / `docs/THEMES.ru.md` (RU).

### Protocols (verified with local servers, 61 tests)
- [x] SSE works on hosts with undici 7 (bundled dispatcher) and reports why a retry happens;
      multi-byte UTF-8 split across chunks decodes correctly.
- [x] WebSocket: the real handshake failure is shown; a 30 s handshake timeout; subprotocols can be
      set in the UI.
- [x] MQTT: graceful DISCONNECT (no Last Will on a normal disconnect); login, password, client id and
      subscribe-on-connect topics in the UI.
- [x] Socket.IO: stops after the retry budget with a terminal event; event filter in the UI.
- [x] gRPC reflection loads transitive dependencies; bad metadata is an error event, not a rejected call.
- [x] GraphQL introspection follows redirects.

### Authorization (verified against spec vectors, 51+ tests)
- [x] AWS SigV4: `x-amz-content-sha256` for S3, single URI encoding for S3.
- [x] Akamai EdgeGrid hashes POST bodies only; Digest honours `stale=true` and supports SHA-512-256;
      NTLM Type 3 flags masked; OAuth 1.0 signs repeated form keys (engine and send-to-terminal).
- [x] Request-bound signatures are recomputed on every redirect hop and never minted for another host.
- [x] Cryptographic nonces for Hawk and OAuth 1.0.
- [x] **OAuth 2.0 browser sign-in**: authorize URL with `state` and PKCE `code_challenge` (S256),
      loopback redirect caught on `http://127.0.0.1:<port>` (RFC 8252), code exchanged automatically;
      the code field also accepts a pasted redirect URL.
- [x] A token refreshed on 401 is stored on the request (or the folder/collection it inherits from).
- [x] An auth that cannot be built (bad JWT JSON, bad PEM…) stops the send with an `auth` error
      instead of sending the request unauthenticated.
- [x] Postman import/export maps AWS, Hawk, NTLM, OAuth 1.0, EdgeGrid, JWT and ASAP natively; an
      unknown scheme imports as "no auth", never as "inherit".

### Backups and data (verified, 46+ tests)
- [x] A corrupt JSON document is moved aside instead of being overwritten by a seed; a corrupt
      workspace list no longer orphans workspaces.
- [x] SQLite backup: repeated ids, global variable ids, junk rows, corrupt files; import only from a
      dialog-picked path.
- [x] JSON/ZIP restore validates the shape like SQLite; «Добавить» re-ids colliding nodes.
- [x] Backup files are written atomically; files up to 256 MB restore (was 25 MB).
- [x] Postman round trip keeps descriptions, disabled collection variables and path variables.
- [x] The Data screen says honestly what a backup contains (typed-in tokens are included).

## 1.3.1 — Panels, tabs, headers, terminal

- [x] **Response layout per tab**: the response position, size and float geometry belong to the
      tab, not the pane — switching tabs brings back how each one was left. A tab shown for the first
      time starts from the default; the layout moves with the tab to another pane and is forgotten
      when the tab closes. The pane layout saved by 1.3.0 is kept for the tab it showed.
- [x] **One set of drop zones**: the sidebar, the response and the request zone light up the same
      four edges. With one pane that is the whole work area; with several, the response and the
      request zone dock inside their own pane. The sidebar can now also dock at the top (three
      columns, resized by its bottom edge).
- [x] **The request zone moves like the other panels**: its whole header (name row) is the grab
      handle, and it carries top / bottom / left / right buttons. Moving it rearranges only its pane;
      the sidebar trades places with the response only when the response itself is moved.
- [x] **Reorder tabs by dragging** them along the tab strip, like browser tabs (the tab takes the
      slot under the pointer; the strip scrolls at its ends). Dragging a tab into the pane grid works
      as before.
- [x] **Automatic headers**: the eye button in the Headers tab (off by default) lists Host,
      User-Agent, Accept, Accept-Encoding, Content-Type, Content-Length and Cookie with the values
      that will be sent. Unticking one leaves it out of the request (`disabledAutoHeaders` on the
      request, honoured by the engine, send-to-terminal and code generation); Host, Content-Length
      and the multipart Content-Type are required and stay on.
- [x] **Send to terminal on Windows**: PowerShell 5.1 no longer fails with «The underlying
      connection was closed» — certificate checks are skipped through a compiled ICertificatePolicy
      (a script-block callback has no runspace on the TLS thread), TLS 1.3 is offered where Windows
      supports it, a failed handshake is retried once and the full error chain is printed. curl on
      Windows runs with `--ssl-no-revoke`, like the engine, so an unreachable CRL/OCSP server does
      not fail the request.

## 1.3.2 — Panels in several panes

- [x] **The sidebar stays put with several panes**: the sidebar and a response trade places only
      while the main window shows a single pane. With several panes (or a maximized one) a
      response moves inside its own pane and never throws the sidebar to the far side of the
      window; a pane window never touches the main window's sidebar.
- [x] **Floating panels stay reachable**: a floating response is kept inside its pane and a
      floating sidebar inside the window whatever they shrink to (a split, a smaller window,
      another monitor), and a drag starts from where the panel is drawn. The floating sidebar and
      console header stay clickable over the titlebar.
- [x] **Short and narrow zones**: a short response area clips and scrolls its own content (the
      empty state drops its illustration) instead of spilling over the request zone; in a narrow
      request zone the URL bar takes two rows — protocol and method, then URL and Send — Send
      keeps only its icon when very narrow, and the description button becomes an icon.
- [x] Verified by driving the app: 35 scenarios with one to four panes, a maximized pane, a pane
      window, floating panels, tab switching, pane swaps and the AI panel.

## 1.3.3 — Test assertions

- [x] **No silent passes**: every `pm.expect(...)` / `pm.response.to` chain is guarded — reading a
      word the runtime does not know (a typo, an unsupported assertion) throws «Invalid or
      unsupported assertion property» and fails the test. `exist`, `NaN`, `finite` and a response's
      `ok` / `json` are real checks (they used to read as `undefined` and pass).
- [x] **Chai chains**: `at`, `same`, `but`, `also`, `still`, `does`, `own`, `any`, `all`, `ordered`;
      `within`, `instanceOf` (built-ins recognised across the sandbox realm, so JSON from the
      response is an `Array`), `satisfy`, `ownProperty`, `oneOf`, `.include.keys`, `.any.keys`,
      `.same.members`, `.ordered.members`, `.lengthOf(n)` and `.lengthOf.above(n)`, `.a`/`.an` as a
      chain (`.an.instanceOf(...)`), aliases `gt/lt/eq/equals/eqls/throws/matches/approximately`,
      nested paths with indexes (`data[0].id`) and `pm.expect.fail()`. Comparisons need a number or a
      date and `.empty` a collection — a wrong type fails even under `.not`.
- [x] **Response assertions** on `pm.response` and `pm.sendRequest` results (also as
      `pm.expect(response)`): `status(code | reason)`, `header(name, value | RegExp)`,
      `body(text | RegExp)`, `jsonBody(path, value)`, `ok`, `success`, `info`, `redirection`,
      `clientError`, `serverError`, `error`, `accepted`, `badRequest`, `unauthorized`, `forbidden`,
      `notFound`, `rateLimited`, `json` (as a property or a call), `html`, `xml`, `withBody`.
      `jsonSchema` fails with «not supported» instead of passing.
- [x] Every snippet of the `script-snippets` pack is run by a test against the runtime.

## 1.3.4 — Console as a dock panel, leaner code

- [x] **The console moves like the other panels**: its header (grip, «Console», the entry count,
      the position buttons, clear, close) is the same strip the sidebar carries. Dragging it lights
      up the four edges of the app body; the top edge is new. It stays a layer over the body rather
      than taking room from the sidebar, the request or the response. Resized by the wall facing
      the body (double-click resets), floated and resized by the corner grip like the sidebar.
- [x] **A narrow console stays tidy**: separate width and height (the 1.3.3 single size seeds
      both), a 280 px minimum width so the header controls fit, the header and the empty state clip
      instead of spilling over the neighbouring panel, the title hides below 340 px, entries drop
      the size and clock time below 520 px. The resize handle keeps both halves grabbable.
- [x] A top/bottom wall drag shows the row-resize cursor over the whole window (it showed
      col-resize over content).
- [x] **Dead code removed**: the `app:platform`, `app:getVersion` and `terminal:preview` IPC
      channels (95 left) with their handlers, preload entries and mocks; unused exports
      (`APP_ID`, `AppSettings`, `DEFAULT_SETTINGS`, `COMMON_CONTENT_TYPES`, `NO_CAPABILITIES`,
      `RealtimeKind`, `extractTokens`, `isCoreLanguage`, `coverage`, `cancelActiveRequest`,
      `terminalPreviewFor`); 46 unused UI strings from `en.json` (47 from `de`/`es`); CSS rules no
      element uses (`json-view`, `code-pre`, `url-flag`, `var-editor`, `req-settings`, …).
- [x] **Copies merged**: one set of document defaults in `src/shared/defaults.ts` (main and renderer
      each had one), one `formatBytes`, one OpenAPI/Swagger schema walker (`main/data/schema.ts`),
      one realtime/gRPC message log (`store/message-log.ts`), one float grip and one wall drag for
      the sidebar, the response, the console and the AI panel.

## 1.3.5 — Narrow panes stay usable, the response can be hidden

- [x] **Hide the response** like the sidebar: the cross in the response header, the pane menu or
      Ctrl/⌘+Shift+B (rebindable) hides the response panel of the active pane, and the request
      takes the whole pane. While hidden, the request header carries «Show the response» with the
      last status code (a spinner while a request runs); gRPC, which has no request header, gets the
      button in a row of its own. Hidden or not is part of the tab's response layout: remembered
      per tab, kept when the tab moves to another pane, saved with the layout; a floating response
      comes back floating.

- [x] **Rows that do not fit scroll sideways with visible controls**: the request tabs (Params…Examples,
      Save, Save as, Code, cURL and its menu), the response tabs and body controls, the Body and Scripts
      sub-bars and the gRPC tabs scroll with the mouse wheel, an arrow at each clipped end and a slider
      along the bottom edge. Inside panes the scrollbar of the request tabs used to be hidden, so the
      buttons past the edge could only be reached with Shift+wheel. The selected tab scrolls into view.
- [x] **A long URL** gets «to the start» / «to the end» buttons at its clipped ends (the caret goes
      there, ready to type), and the wheel scrolls it sideways.
- [x] **The response header** (HTTP, realtime, gRPC) scrolls its status, time, size and actions, while
      the grip and the position buttons stay pinned at its end.
- [x] **Narrow panels fold**: below 980 px of request zone Save as, Code and cURL keep only their
      icons, below 760 px Save does too, below 860 px the Scripts hint gives way to the snippets
      button; a response below 700 px drops the «Ask AI» label and the header count; below 420 px the
      five position buttons of the request, the response or the console fold into one button with a
      menu; below 360 px the protocol and method share one row and the URL and Send the next.
- [x] **The side panels give way**: when the sidebar and the AI panel together leave the workspace
      less than 360 px, both shrink (down to 200 px and 280 px) instead of squeezing the request panes
      to a sliver.

## 1.4.0 — Tab groups, trash, the response as you left it

- [x] **Tab groups**, like browser tab groups (local only — nothing is synced anywhere). Right-click a
      tab → «Add to new group» / «Add to group» (submenu with the existing groups) / «Remove from group».
      A group has a name and one of nine colours; its tabs always sit together, underlined in the group
      colour, behind a label. Clicking the label collapses the group to the label and a tab count (the
      active tab moves to the nearest tab outside it) and expands it again; showing a hidden tab — from
      the sidebar, the palette or Ctrl+Tab — unfolds its group. Right-clicking the label opens the
      editor: name, colour, «New tab in group», collapse/expand, «Ungroup», «Close group». Dragging a tab
      between two tabs of a group puts it into the group, dragging it away takes it out; dragging the
      label moves the whole group and never splits another one. «Open the requests as a tab group» in a
      folder or collection menu opens all its requests as one named group. Groups are part of the
      workspace's tabs document (`TabsDoc.groups`, `TabModel.groupId`), normalised on every change
      (`normalizeGroups`: unknown groups dropped, empty groups removed, members kept contiguous) and
      shared with detached pane windows.
- [x] **Trash** for deleted items, per workspace (`trash` document). Requests, folders, collections,
      environments, environment/global/collection variables, response examples and the cleared history
      go to the trash instead of disappearing; each deletion shows a toast with «Restore». The Trash
      dialog (sidebar footer, command palette) lists them with kind, place and time, filters them,
      restores one or deletes it forever, and empties the trash. A restored item returns to its old
      parent and index; when the parent is gone too it lands in a «Restored» collection (a variable of a
      deleted environment or collection becomes global); ids taken again in the meantime are replaced.
      Entries are kept 30 days (at most 300). Deleting a folder or an environment no longer asks for
      confirmation — it can be undone.
- [x] **The response comes back as it was left.** The response panel is rebuilt whenever its tab is
      shown again; the selected response tab (Body, Headers, Cookies, Tests, Visualize, plugin panels),
      the Pretty/Raw/Preview view, the filter and the scroll position are now kept per tab
      (`store/request-ui.ts`, `lib/view-memory.ts`) and restored on return; a new response starts at
      the top. The request body and the scripts editors keep their scroll per tab too. (The panel's
      position, size and hidden state were already per tab since 1.3.1.)
- [x] **`{{` hints in the code editors** (request body, scripts) were invisible: a global `.main`
      layout class and a Tailwind `contents` utility collapsed the rows of Monaco's suggestion list, so
      only the icons showed. The layout class is now `.app-main` and `contents` is blocklisted in
      Tailwind. Inside JSON strings Monaco also closed the list on the first letter after `{{$`; the
      editors now re-open it while the caret is inside a `{{…` reference, so dynamic variables
      (`{{$randomInt}}`, `{{$guid}}`…) are offered as you type.
- [x] **Long bodies wrap, Beautify is tolerant.** A raw body with a line longer than 120 characters
      (a pasted minified JSON, a token) wraps automatically. Beautify formats JSON with unquoted
      `{{variables}}` (masked, parsed, put back) and, when the text is not JSON at all — stray or
      missing braces, comments, trailing commas — re-indents it by its brackets without dropping any
      character.
- [x] **OAuth 2.0 «Get token» resolves `{{variables}}`.** The token, device and browser sign-in calls are made
      from the Authorization tab, not through the request engine, and used to send Token URL, Client ID,
      secret, scope and the rest as typed — `{{baseUrl}}/oauth/token` failed. They are now resolved with the
      request's variables.
- [x] **Low windows:** below 620 px of height the footer of a side-docked sidebar folds into one row of
      icons (Runner, Find & replace, Trash, Console, Settings — tooltips kept), so the collection tree
      keeps its room.

## 1.4.1 — Drag tabs into groups, pane buttons that always click

- [x] **Drag a tab into a group.** Drag and drop follows the pointer: a tab dragged over a group's label
      or its tabs (a folded group: its label, which then unfolds) joins that group, and the label lights
      up while it is the target; dragged away from every group it leaves — the only tab of a group takes
      the group along. `moveTab` takes the target group from the strip (`groupUnder`), and without it the
      neighbours of the slot still decide. A saved request dragged from the sidebar opens on the strip:
      in the group whose label it is dropped on, elsewhere as a plain tab at that spot.
- [x] **Pane header buttons always click.** The header is the handle that moves a pane, so it is
      `draggable`: a hand moving 4 px or more while clicking started a pane drag and the click on
      maximize, «open in a window» or close was lost (the tab close cross had the same problem). While a
      control is pressed, the header or the tab stops being draggable (`holdDragOnControls`, lib/dnd.ts).
      Each pane is a width container: below 300 px the header keeps only the «…» menu and the close
      cross — maximize and «open in a window» are now the first items of the menu — and below 210 px the
      grip goes too, so nothing is cut off.

## 1.4.2 — Neighbour groups, trash retention, a getting-started kit

- [x] **Neighbour groups fold on their own.** Folding a group that holds the active tab used to hand
      the tab to its right-hand neighbour and unfold that group, so two groups side by side always
      flipped together. `setGroupCollapsed` now passes the active tab only to a tab still on view
      (ungrouped or in an unfolded group); with none, the request stays on screen and the folded label
      is outlined (`holds-active`).
- [x] **A drop between two groups joins neither.** `groupUnder` leaves the edges of every group's
      stretch to no group — the left half of the label (a quarter on each side of a folded one) and the
      right third of the last tab, at most 48 px — and two groups side by side get a 12 px gap. A
      request dropped from the sidebar onto a group opens right at the drop spot instead of at the
      group's end.
- [x] **Trash retention setting.** Settings → Data → «Срок хранения в корзине»: 1, 3, 7, 14, 30
      (default), 60, 90 or 180 days, a year, or until the trash is emptied (`trashRetentionDays`, 0).
      A shorter period that would drop items already in the trash asks first; the trash dialog and the
      help follow the setting. The row also opens the trash.
- [x] **Low-power mode with the new features.** Checked in low-power mode: `{{` and `{{$` hints,
      wrapping of long pasted lines and Beautify in the plain editor, the response kept per tab
      (scroll and sub-tab), tab groups and the trash. The marks that were drawn with a shadow alone —
      the active pane's line, a tab shown in another pane, the chosen group colour, the lit drop edge,
      the outline of a folded group — come back as outlines or flat strips, since the mode turns
      shadows off.
- [x] **Getting-started kit.** `getting-started/` holds a step-by-step guide for beginners
      ([EN](../getting-started/README.md) · [RU](../getting-started/README.ru.md)), numbered scripts
      for Windows, macOS and Linux (install, start, demo service, tests, installer) behind one
      `helper.mjs`, and the demo service with ready-made collections, environments and runner data files.
- [x] **Help in German and Spanish.** The Help screen was never translated for the «Дополнительные
      языки» pack and fell back to English; its 71 strings are now in `de.json` and `es.json`, together
      with 12 UI labels the help refers to (low-power mode, My themes, Navigation, three plugin names…).

## 1.5.0 — Selecting several items, the app icon, copies, independent groups

- [x] **Ticking rows in the collections tree.** The tick button in the Collections header, or
      Ctrl/⌘+click on a row, turns selecting on: every collection, folder and request gets a checkbox
      and a click on a row ticks it. A ticked folder covers what is inside it; unticking a row ticked
      through its folder ticks its siblings instead (`toggleTick`, `src/renderer/lib/tree-select.ts`).
      The bar under the tree (`SelectionBar`) shows the count and acts on the top-most ticks: open in
      tabs, open as one tab group, duplicate, move into a folder, export as one Postman v2.1 file, run
      in the runner (the requests ticked in its list), delete to the trash (asks first, every item
      restorable on its own). The same actions are in the context menu of a ticked row, ticked rows
      drag together (`moveNodes`), and Esc ends selecting — but not the Esc that closes a dialog, a
      menu or a field's suggestion list.
- [x] **Exporting a selection.** One collection (whole, or cut down to the ticks with its folder
      structure, auth, variables and scripts) passes through; ticks in several collections become their
      folders in one file, their variables merged (`selectionExport`).
- [x] **Copies ask for a name and a place.** «Duplicate…» in the sidebar opens a dialog: «Name (копия)»
      or one's own name, and where the copy goes — right after the original by default, or any folder
      (a folder never into itself; a collection stays at the top level). Several ticks are copied next
      to their originals or all into one folder. Only the copied node is renamed; what is inside a
      copied folder keeps its names. A duplicated tab remembers its original (`copyOf`): saving it
      asks the same question and offers the original's folder; Save As on a saved request offers its
      own folder (`saveDefaults`, `src/renderer/lib/copy-target.ts`).
- [x] **Independent tab groups.** «Open requests as a tab group» gives the group tabs of its own
      (`openSaved(..., { fresh: true })`): a request already open in another group or outside groups
      keeps its tab, and closing the new group never takes that tab along. Opening the same folder
      again returns to its group (`sourceId`) and adds only the requests it lacks. A sidebar click
      reuses the tab nearest to the active one (`pickOpenTab`); a request dropped onto a group opens a
      tab there instead of pulling one out of another group. Saving a request updates its clean tabs
      in other groups; renaming it in the sidebar updates every tab of it (`renameSaved`).
- [x] **The app icon.** Settings → Appearance → «App icon»: nine presets, «Create your own» (shape,
      two background colours, one of 15 glyphs or one or two letters, glyph colour), icons from the new
      «App icon pack» plugin (`plugins/icon-pack`, capability `icons.extra`, 18 icons) and «My icons» —
      a picture (PNG, JPEG, SVG, WebP, GIF, BMP, ICO, fitted into 256×256) or a JSON icon description
      ([icon guide](ICONS.md)). The renderer draws the icon on a canvas and hands a PNG to the main
      process (`src/main/app-icon.ts`), which sets it on every window and the Dock and keeps it in
      `userData` for the next start. On Windows an option also re-points the installed app's shortcuts
      (desktop, Start menu, taskbar pin) at a generated `.ico`; «Relay» puts the original back. Pack and
      file icons are validated like themes (colour allowlist, PNG data URLs only).
- [x] **A slider on the tab strip.** The strip is an `HScroll` row now: arrows at the clipped ends,
      a slider along the bottom edge that can be dragged, the wheel, and the open tab kept in view.
- [x] **The unsaved-changes dot.** It swapped with the close cross through a 0.12 s fade, so both were
      drawn at once for a moment (on leaving a dirty tab, on the first edit of the active one); they
      swap at once now. A tab is dirty only while its request differs from the saved one — an edit
      taken back by hand or by Ctrl+Z clears the dot; a blank tab typed in and erased stays clean
      (`requestsDiffer`).
- [x] **Postman parity in scripts.** `pm.variables.set` used to stay inside the script that called it:
      a value set in a pre-request script never reached the request's `{{variables}}`, the next script
      or the tests. The local scope now travels through every script of a send (folder pre-request →
      request pre-request → tests) and resolves the request, in a tab and in the runner
      (`ScriptRunResult.localVariables`). Added `pm.variables.replaceIn`, `pm.variables.toObject`,
      `atob`/`btoa` and a top-level `await` (such a script runs as an async function). The runner also
      reads collection variables after the pre-request scripts, so one set there applies to the same
      request.
- [x] **Narrow panes.** A request zone narrower than 300 px (16 panes in a small window) drops the
      rename pencil and lets the name take the row instead of one letter.
- [x] **Licence file.** `LICENSE` (MIT) at the repository root, matching `package.json`.
- [x] **Verified end to end** in the built app over the DevTools protocol: 35 checks of the new
      features, 32 layout checks (four window sizes × 1/2/4/8/16 panes, the navigation and the response
      on every edge, the new dialogs and settings at 940×600 — no covered or off-window control), and
      41 checks of the core: a 35-request runner pass against a local service (all methods and body
      types, Basic, Bearer, inherited, API key in a header and the query, Digest, OAuth 2.0 client
      credentials, AWS SigV4, Hawk, JWT, OAuth 1.0, pre-request and test scripts, pm.sendRequest,
      collection and environment variables, cookies, redirects), WebSocket and SSE.

## 1.5.1 — The icon after a restart, the URL position, Postman URLs, terminal runs

- [x] **The app icon stays on the taskbar (Windows).** A window with no identity of its own is resolved
      by the taskbar through the executable to a shortcut of it, and that shortcut's icon is drawn, so a
      desktop shortcut kept the original icon on the taskbar. A window showing a custom icon now has an
      App User Model ID of its own (`win.setAppDetails`), set before it is shown, and the icon changes
      on it at once. When Relay is pinned the window keeps its identity, so that it stays one button
      with its pin, and the pin's shortcut takes the picture whatever the shortcuts switch says. The
      icon is re-applied at every start, which repairs a recreated shortcut; an unchanged icon rewrites
      nothing. Only shortcuts Relay itself pointed at its `.ico` are ever put back.
- [x] **A long URL stays where it was scrolled.** Chromium brings a text field back to its start when it
      loses focus, and a tab switch showed the next URL at the previous one's offset. The position is
      now kept per tab and per saved request: after leaving the field, on another tab, on a request
      closed and opened again and after a restart (`scrollKeys` of `HighlightedInput`, in
      `localStorage`, last 300). Left at the very end, a field stays at the end at any window width.
- [x] **Postman URLs are exported whole.** `url.raw` held no query string, and `protocol`, `host`,
      `port` and `path` were missing, while Postman reads those parts first: the address came out
      short. Export now writes all of them, `hash` and `auth` as well, with `{{variables}}` kept whole.
      Import keeps a fragment and a repeated key, reads `hash` and `auth`, and an empty `raw` falls back
      to the parts.
- [x] **The URL field keeps a `#fragment`.** It used to be dropped once a query was typed in front of
      it; the query is now shown before the fragment (`@shared/url`).
- [x] **Send to terminal with a complex request.** Pre-request scripts run first, as in a normal send,
      so a token a script fetched and `pm.variables` are in the command; only tests are left out.
      Checked by really running `curl.exe` and Windows PowerShell 5.1 against a local service.
      - PowerShell follows redirects itself, by the engine's rules: .NET dropped `Authorization` on
        every automatic redirect and kept other credential headers on a foreign host. A `Cookie` header
        was never sent at all (the cmdlet's cookie container replaces it); cookies now go through a web
        session, which also carries the ones a hop sets. 301/302/303 become GET without the body, 307
        and 308 keep both, and a chain leaving the origin loses credentials. Redirects switched off no
        longer print an error.
      - curl: POST is no longer forced with `-X`, which kept it a POST after a 301/302/303. Other
        methods use `--follow` where this curl has it (8.16+). The cookie engine is on, so a cookie set
        by one hop reaches the next, on one `Cookie` line.
      - curl, HTTPie and wget keep custom credential headers on a redirect to another origin; the
        terminal says which ones before the output. On that GET curl also repeats `Content-Type`.
- [x] **Verified** on the packaged build: the icon on the taskbar through two restarts with a desktop
      shortcut on the same executable; 12 checks of shortcuts and pins in a sandboxed `APPDATA`; 23 of
      the URL position; 30 redirect scenarios run for real through curl and PowerShell; 19 of terminal
      and normal sends from the app with a script-fetched token and a redirect chain.

## Out of scope (needs a hosted backend)

- Cloud sync, team workspaces, sharing links, mock servers, monitors, in-cloud history.
