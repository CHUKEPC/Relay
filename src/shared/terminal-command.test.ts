import { describe, expect, it } from 'vitest'
import { buildTerminalScript, psNativeArg, psQuote, shQuote, toolsFor, type TerminalRequest } from './terminal-command'

const base = (over: Partial<TerminalRequest> = {}): TerminalRequest => ({
  method: 'POST',
  url: 'https://api.example.com/items?x=1',
  headers: [
    ['Content-Type', 'application/json'],
    ['X-Evil', `$(rm -rf ~); "quoted" 'single' \`tick\``]
  ],
  body: { kind: 'text', text: '{"name":"Иван","q":"a\'b"}' },
  insecure: false,
  followRedirects: true,
  maxRedirects: 10,
  timeoutSec: 30,
  compressed: false,
  notes: [],
  credentialHeaders: [],
  ...over
})

const file = (s: { files: { name: string; content: string }[] }, name: string) => s.files.find((f) => f.name === name)?.content ?? ''

describe('quoting', () => {
  it('POSIX single quotes survive every shell metacharacter', () => {
    expect(shQuote(`a'b`)).toBe(`'a'\\''b'`)
    expect(shQuote('$(x) `y` "z"')).toBe(`'$(x) \`y\` "z"'`)
  })
  it('PowerShell literals double single quotes (incl. typographic ones)', () => {
    expect(psQuote(`it's`)).toBe(`'it''s'`)
    expect(psQuote('a’b')).toBe(`'a’’b'`)
    expect(psQuote('$env:SECRET')).toBe(`'$env:SECRET'`)
  })
  it('native arguments escape quotes for Windows PowerShell 5.1', () => {
    expect(psNativeArg('{"a":1}')).toBe(`'{\\"a\\":1}'`)
    expect(psNativeArg('C:\\dir with space\\')).toBe(`'C:\\dir with space\\\\'`)
  })
})

describe('curl', () => {
  it('puts everything in a curl config, quoted for curl', () => {
    const s = buildTerminalScript('curl', base({ insecure: true, credentials: { scheme: 'digest', username: 'u', password: 'p"w' } }), 'linux', '/tmp/relay-term-abc')
    const cfg = file(s, 'request.curlrc')
    expect(cfg).toContain('url = "https://api.example.com/items?x=1"')
    expect(cfg).not.toContain('request =')
    expect(cfg).toContain('header = "X-Evil: $(rm -rf ~); \\"quoted\\" \'single\' `tick`"')
    expect(cfg).toContain('data-binary = "@/tmp/relay-term-abc/body.txt"')
    expect(cfg).toContain('digest')
    expect(cfg).toContain('user = "u:p\\"w"')
    expect(cfg).toContain('insecure')
    expect(cfg).toMatch(/location\nmax-redirs = 10/)
    expect(file(s, 'body.txt')).toBe('{"name":"Иван","q":"a\'b"}')
    // The shell script only runs `curl -K <file>` — request data never reaches the shell.
    const run = file(s, 'run.sh')
    expect(run).toContain(`curl -K '/tmp/relay-term-abc/request.curlrc'`)
    expect(run).not.toContain('rm -rf ~')
    expect(s.entry).toBe('run.sh')
  })

  it('never forces POST with -X, so a redirect can turn it into GET', () => {
    const bodyless = base({ headers: [], body: { kind: 'none' } })
    const cfg = file(buildTerminalScript('curl', bodyless, 'linux', '/t'), 'request.curlrc')
    expect(cfg).not.toContain('request =')
    expect(cfg).toContain('data-binary = ""')
    expect(cfg).toContain('header = "Content-Type:"')
    const typed = file(buildTerminalScript('curl', base({ body: { kind: 'none' } }), 'linux', '/t'), 'request.curlrc')
    expect(typed).not.toContain('header = "Content-Type:"')
    expect(buildTerminalScript('curl', base(), 'linux', '/t').preview).not.toContain('-X POST')
  })

  it('lets other methods follow the redirect rules where curl can', () => {
    const put = buildTerminalScript('curl', base({ method: 'PUT' }), 'win32', 'C:\\t')
    expect(file(put, 'request.curlrc')).toContain('request = "PUT"')
    expect(file(put, 'request.curlrc')).not.toMatch(/^location$/m)
    expect(file(put, 'run.ps1')).toContain("--follow")
    expect(file(put, 'run.ps1')).toContain('$relayFollow')
    const linux = buildTerminalScript('curl', base({ method: 'DELETE', body: { kind: 'none' } }), 'linux', '/t')
    expect(file(linux, 'run.sh')).toContain('"$relay_follow"')
    expect(file(buildTerminalScript('curl', base({ method: 'GET', body: { kind: 'none' } }), 'linux', '/t'), 'run.sh')).not.toContain('relay_follow')
    // Without redirects there is nothing to choose.
    expect(file(buildTerminalScript('curl', base({ method: 'PUT', followRedirects: false }), 'linux', '/t'), 'run.sh')).not.toContain('relay_follow')
  })

  it('carries cookies through a redirect chain on one header line', () => {
    const cookie: [string, string] = ['Cookie', 'a=1; b=2']
    const cfg = file(buildTerminalScript('curl', base({ headers: [cookie] }), 'linux', '/t'), 'request.curlrc')
    expect(cfg).toContain('cookie = "a=1; b=2"')
    expect(cfg).toContain('cookie = ""')
    expect(cfg).not.toContain('header = "Cookie')
    const off = file(buildTerminalScript('curl', base({ headers: [cookie], followRedirects: false }), 'linux', '/t'), 'request.curlrc')
    expect(off).toContain('header = "Cookie: a=1; b=2"')
    expect(off).not.toContain('cookie =')
  })

  it('warns about credential headers a redirect would carry away', () => {
    const creds = { credentialHeaders: ['Authorization', 'X-Api-Key'] }
    expect(file(buildTerminalScript('curl', base(creds), 'linux', '/t', 'en'), 'notes.txt')).toContain('X-Api-Key')
    expect(file(buildTerminalScript('curl', base(creds), 'linux', '/t', 'en'), 'notes.txt')).not.toContain('Authorization')
    expect(file(buildTerminalScript('wget', base(creds), 'linux', '/t', 'en'), 'notes.txt')).toContain('Authorization, X-Api-Key')
    expect(file(buildTerminalScript('curl', base({ ...creds, followRedirects: false }), 'linux', '/t', 'en'), 'notes.txt')).toBe('')
    expect(file(buildTerminalScript('curl', base({ credentialHeaders: ['Authorization'] }), 'linux', '/t', 'en'), 'notes.txt')).toBe('')
  })

  it('uses --head for HEAD instead of -X HEAD', () => {
    const s = buildTerminalScript('curl', base({ method: 'HEAD', body: { kind: 'none' } }), 'darwin', '/tmp/d')
    expect(file(s, 'request.curlrc')).toMatch(/^head$/m)
    expect(file(s, 'request.curlrc')).not.toContain('request = "HEAD"')
    expect(s.preview).toContain('-I')
    expect(s.entry).toBe('run.command')
  })

  it('sends form fields as literal strings and files by path', () => {
    const s = buildTerminalScript(
      'curl',
      base({ body: { kind: 'form', fields: [{ name: 'note', value: '@/etc/passwd' }, { name: 'doc', filePath: '/home/u/a;b.pdf', contentType: 'application/pdf' }] } }),
      'linux',
      '/tmp/d'
    )
    const cfg = file(s, 'request.curlrc')
    expect(cfg).toContain('form-string = "note=@/etc/passwd"')
    expect(cfg).toContain('form = "doc=@\\"/home/u/a;b.pdf\\";type=application/pdf"')
  })

  it('runs curl.exe from a BOM-prefixed PowerShell script on Windows', () => {
    const s = buildTerminalScript('curl', base(), 'win32', 'C:\\Users\\A B\\AppData\\Local\\Temp\\relay-term-x')
    const run = s.files.find((f) => f.name === 'run.ps1')!
    expect(run.bom).toBe(true)
    expect(run.content).toContain(`& curl.exe -K 'C:\\Users\\A B\\AppData\\Local\\Temp\\relay-term-x\\request.curlrc'`)
    expect(file(s, 'request.curlrc')).toContain('data-binary = "@C:\\\\Users\\\\A B\\\\AppData\\\\Local\\\\Temp\\\\relay-term-x\\\\body.txt"')
    expect(s.preview.startsWith('curl.exe')).toBe(true)
  })

  it('skips revocation checks on Windows unless SSL checks are off anyway', () => {
    const win = buildTerminalScript('curl', base(), 'win32', 'C:\\t\\d')
    expect(file(win, 'request.curlrc')).toMatch(/^ssl-no-revoke$/m)
    expect(win.preview).toContain('--ssl-no-revoke')
    const insecure = buildTerminalScript('curl', base({ insecure: true }), 'win32', 'C:\\t\\d')
    expect(file(insecure, 'request.curlrc')).not.toContain('ssl-no-revoke')
    expect(insecure.preview).toContain('-k')
    const linux = buildTerminalScript('curl', base(), 'linux', '/tmp/d')
    expect(file(linux, 'request.curlrc')).not.toContain('ssl-no-revoke')
  })

  it('never prints the digest password in the preview', () => {
    const s = buildTerminalScript('curl', base({ credentials: { scheme: 'ntlm', username: 'u', password: 'topsecret' } }), 'linux', '/tmp/d')
    expect(s.preview).not.toContain('topsecret')
    expect(file(s, 'command.txt')).not.toContain('topsecret')
  })
})

describe('HTTPie / wget / PowerShell', () => {
  it('HTTPie on Linux: every argument single-quoted, body from stdin', () => {
    const s = buildTerminalScript('httpie', base(), 'linux', '/tmp/d')
    const run = file(s, 'run.sh')
    expect(run).toContain(`http '--follow' '--max-redirects=10' '--timeout=30' 'POST' 'https://api.example.com/items?x=1'`)
    expect(run).toContain(`'X-Evil:$(rm -rf ~); "quoted" '\\''single'\\'' \`tick\`'`)
    expect(run).toContain(`< '/tmp/d/body.txt'`)
  })

  it('wget has no multipart — says so instead of sending a wrong body', () => {
    const s = buildTerminalScript('wget', base({ body: { kind: 'form', fields: [{ name: 'a', value: '1' }] } }), 'linux', '/tmp/d')
    expect(file(s, 'notes.txt')).toContain('multipart')
    expect(file(s, 'run.sh')).not.toContain('--body')
  })

  it('PowerShell moves restricted headers to parameters and reads the body as bytes', () => {
    const s = buildTerminalScript('powershell', base({ headers: [['Content-Type', 'application/json'], ['User-Agent', 'x'], ['X-A', "it's"]] }), 'win32', 'C:\\t\\d')
    const run = file(s, 'run.ps1')
    expect(run).toContain(`$params.ContentType = 'application/json'`)
    expect(run).toContain(`$params.UserAgent = 'x'`)
    expect(run).toContain(`'X-A' = 'it''s'`)
    expect(run).not.toMatch(/'Content-Type' =/)
    expect(run).toContain(`[System.IO.File]::ReadAllBytes('C:\\t\\d\\body.txt')`)
  })

  it('PowerShell follows redirects itself, so Authorization survives them', () => {
    const run = file(buildTerminalScript('powershell', base({ headers: [['Authorization', 'Bearer t'], ['X-Api-Key', 'k']], credentialHeaders: ['Authorization', 'X-Api-Key'], maxRedirects: 7 }), 'win32', 'C:\\t'), 'run.ps1')
    expect(run).toContain('$params.MaximumRedirection = 0')
    expect(run).toContain('$relayMaxRedirects = 7')
    expect(run).toContain("$relayCredentials = @('Authorization', 'X-Api-Key')")
    expect(run).toContain('-ErrorAction SilentlyContinue')
    expect(run).toContain("$params.Method = 'GET'; $params.Remove('Body'); $params.Remove('ContentType')")
    expect(run).toContain('GetLeftPart([UriPartial]::Authority)')
    expect(file(buildTerminalScript('powershell', base({ followRedirects: false }), 'win32', 'C:\\t'), 'run.ps1')).toContain('$relayMaxRedirects = 0')
  })

  it('PowerShell puts cookies in the session, where they are actually sent', () => {
    const run = file(buildTerminalScript('powershell', base({ headers: [['Cookie', "a=1; b=it's"]] }), 'win32', 'C:\\t'), 'run.ps1')
    expect(run).toContain('$params.WebSession = New-Object Microsoft.PowerShell.Commands.WebRequestSession')
    expect(run).toContain(`New-Object System.Net.Cookie('a', '1', '/')`)
    expect(run).toContain(`New-Object System.Net.Cookie('b', 'it''s', '/')`)
    expect(run).not.toMatch(/'Cookie' =/)
  })

  it('PowerShell 5.1 TLS: modern protocols, a compiled trust-all policy, one handshake retry', () => {
    const strict = file(buildTerminalScript('powershell', base(), 'win32', 'C:\\t\\d'), 'run.ps1')
    expect(strict).toContain('[Net.SecurityProtocolType]::Tls12')
    expect(strict).toContain("[Net.SecurityProtocolType]'Tls13'")
    expect(strict).not.toContain('RelayTrustAllCerts')
    // A script-block callback runs without a runspace on the TLS thread and
    // fails every handshake with «The underlying connection was closed».
    expect(strict).not.toContain('ServerCertificateValidationCallback')
    expect(strict).toContain("('SecureChannelFailure', 'SendFailure') -contains")
    expect(strict).toContain('Get-RelayError $_.Exception')
    const insecure = file(buildTerminalScript('powershell', base({ insecure: true }), 'win32', 'C:\\t\\d'), 'run.ps1')
    expect(insecure).toContain('System.Net.ICertificatePolicy')
    expect(insecure).toContain('[Net.ServicePointManager]::CertificatePolicy = New-Object RelayTrustAllCerts')
    expect(insecure).not.toContain('ServerCertificateValidationCallback')
  })

  it('offers the right tools per OS', () => {
    expect(toolsFor('win32')).toEqual(['curl', 'httpie', 'powershell'])
    expect(toolsFor('linux')).toContain('wget')
  })

  it('removes its own temp folder after the run', () => {
    expect(file(buildTerminalScript('curl', base(), 'linux', '/tmp/d'), 'run.sh')).toContain(`rm -rf -- '/tmp/d'`)
    expect(file(buildTerminalScript('curl', base(), 'win32', 'C:\\t\\d'), 'run.ps1')).toContain(`Remove-Item -LiteralPath 'C:\\t\\d' -Recurse -Force`)
  })
})
