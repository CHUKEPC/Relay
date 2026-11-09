/**
 * The app icon the user picked in Settings → Appearance. The renderer draws it
 * and hands over a 256×256 PNG; here it goes onto every window (the taskbar
 * button on Windows and Linux), the Dock on macOS, and — when asked for, on
 * Windows — the app's own shortcuts. The PNG is kept in userData so the next
 * start shows it from the first frame. «Relay» puts the original icon back.
 *
 * On Windows the picture on a window is not enough. As long as a window has no
 * identity of its own, the taskbar resolves it through the executable to any
 * shortcut of that executable and draws THAT shortcut's icon, so a desktop
 * shortcut alone kept the original icon on the taskbar. A window showing a
 * custom icon therefore gets an App User Model ID nothing else carries — unless
 * Relay is pinned: an id of its own would split the running window from its pin
 * into two buttons, so there the pin's shortcut takes the picture instead.
 */
import { existsSync, mkdirSync, readdirSync, readFileSync, renameSync, rmSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { app, BrowserWindow, ipcMain, nativeImage, shell, type NativeImage, type ShortcutDetails } from 'electron'
import { IPC, type AppIconResult } from '@shared/ipc-contract'
import { ICON_IMAGE_MAX } from '@shared/app-icon'

const PNG_FILE = 'app-icon.png'
const ICO_FILE = 'app-icon.ico'
const ICO_SIZES = [16, 24, 32, 48, 64, 128, 256]
/** `appId` from electron-builder.yml: what the installer's shortcuts carry. */
const BASE_APP_ID = 'com.relay.apiclient'
const CUSTOM_ICON_APP_ID = `${BASE_APP_ID}.custom-icon`

const iconDir = (): string => app.getPath('userData')
const pngPath = (): string => join(iconDir(), PNG_FILE)
const icoPath = (): string => join(iconDir(), ICO_FILE)

/** The custom icon chosen earlier, for a window about to be created. */
export function savedAppIcon(): NativeImage | undefined {
  try {
    if (!existsSync(pngPath())) return undefined
    const img = nativeImage.createFromPath(pngPath())
    return img.isEmpty() ? undefined : img
  } catch {
    return undefined
  }
}

/** Put the saved icon on the Dock (macOS) — the windows take it when created. */
export function applySavedAppIcon(): void {
  const img = savedAppIcon()
  if (img && process.platform === 'darwin') app.dock?.setIcon(img)
}

/**
 * An .ico holding PNG images (Windows Vista and later read those), one per
 * size, so Explorer has a sharp picture for every place it shows a shortcut.
 */
export function buildIco(pngs: { size: number; data: Buffer }[]): Buffer {
  const header = Buffer.alloc(6)
  header.writeUInt16LE(0, 0)
  header.writeUInt16LE(1, 2)
  header.writeUInt16LE(pngs.length, 4)
  const entries: Buffer[] = []
  let offset = 6 + 16 * pngs.length
  for (const { size, data } of pngs) {
    const e = Buffer.alloc(16)
    e.writeUInt8(size >= 256 ? 0 : size, 0)
    e.writeUInt8(size >= 256 ? 0 : size, 1)
    e.writeUInt8(0, 2)
    e.writeUInt8(0, 3)
    e.writeUInt16LE(1, 4)
    e.writeUInt16LE(32, 6)
    e.writeUInt32LE(data.length, 8)
    e.writeUInt32LE(offset, 12)
    offset += data.length
    entries.push(e)
  }
  return Buffer.concat([header, ...entries, ...pngs.map((p) => p.data)])
}

function writeAtomic(path: string, data: Buffer): void {
  mkdirSync(iconDir(), { recursive: true })
  const tmp = `${path}.tmp`
  writeFileSync(tmp, data)
  renameSync(tmp, path)
}

/** Where Windows keeps the shortcuts of taskbar pins. */
function pinnedDir(): string | null {
  return process.env.APPDATA ? join(process.env.APPDATA, 'Microsoft', 'Internet Explorer', 'Quick Launch', 'User Pinned', 'TaskBar') : null
}

/** Where the shortcuts the installer (or the user) made live. */
function shortcutDirs(): string[] {
  const roaming = process.env.APPDATA
  const dirs = [app.getPath('desktop')]
  if (roaming) dirs.push(join(roaming, 'Microsoft', 'Windows', 'Start Menu', 'Programs'))
  if (process.env.PUBLIC) dirs.push(join(process.env.PUBLIC, 'Desktop'))
  return dirs
}

const samePath = (a: string | undefined, b: string): boolean => !!a && a.toLowerCase() === b.toLowerCase()

interface OwnShortcut {
  file: string
  link: ShortcutDetails
}

/** The shortcuts in `dirs` that start this very executable; other programs' are left out. */
function ownShortcuts(dirs: (string | null)[]): OwnShortcut[] {
  if (process.platform !== 'win32') return []
  const found: OwnShortcut[] = []
  for (const dir of dirs) {
    if (!dir) continue
    let names: string[] = []
    try {
      names = existsSync(dir) ? readdirSync(dir).filter((f) => f.toLowerCase().endsWith('.lnk')) : []
    } catch {
      continue
    }
    for (const name of names) {
      const file = join(dir, name)
      try {
        const link = shell.readShortcutLink(file)
        if (samePath(link.target, process.execPath)) found.push({ file, link })
      } catch {
        // Not a readable shortcut.
      }
    }
  }
  return found
}

const isPinned = (): boolean => ownShortcuts([pinnedDir()]).length > 0

/**
 * Point this executable's shortcuts at `ico`. The taskbar pin always follows
 * the icon (its button is drawn from it); the others only with `others`. With
 * no `ico`, and for the others when they are switched off, only the shortcuts
 * Relay itself pointed at its .ico go back to the executable's icon — ones it
 * never changed stay exactly as they are. Returns how many were changed or
 * already show the icon asked for.
 */
function syncShortcuts(ico: string | null, others: boolean): number {
  if (process.platform !== 'win32' || !app.isPackaged) return 0
  let n = 0
  const apply = (links: OwnShortcut[], want: string | null): void => {
    for (const { file, link } of links) {
      try {
        if (want && samePath(link.icon, want)) {
          n++
          continue
        }
        if (!want && !samePath(link.icon, icoPath())) continue
        if (shell.writeShortcutLink(file, 'update', { target: link.target, icon: want ?? process.execPath, iconIndex: 0 })) n++
      } catch {
        // Not ours to change (an all-users shortcut without rights).
      }
    }
  }
  apply(ownShortcuts([pinnedDir()]), ico)
  apply(ownShortcuts(shortcutDirs()), others ? ico : null)
  return n
}

function writeIco(img: NativeImage): void {
  const pngs = ICO_SIZES.map((size) => ({ size, data: (size === img.getSize().width ? img : img.resize({ width: size, height: size, quality: 'best' })).toPNG() }))
  writeAtomic(icoPath(), buildIco(pngs))
}

/** The original icon (shipped next to the app as `icon.png`), to put back after a custom one. */
function defaultImage(): NativeImage | undefined {
  const file = app.isPackaged ? join(process.resourcesPath, 'icon.png') : join(app.getAppPath(), 'build', 'icon.png')
  if (!existsSync(file)) return undefined
  const img = nativeImage.createFromPath(file)
  return img.isEmpty() ? undefined : img
}

/** Take a window off (or put it back onto) the identity it shares with the shortcuts — see the note at the top. */
function setWindowIdentity(win: BrowserWindow, custom: boolean): void {
  if (process.platform === 'win32' && !isPinned()) win.setAppDetails({ appId: custom ? CUSTOM_ICON_APP_ID : BASE_APP_ID })
}

/** For a window about to be shown: the identity that goes with the saved icon. */
export function adoptSavedIconIdentity(win: BrowserWindow): void {
  if (existsSync(pngPath())) setWindowIdentity(win, true)
}

function applyToWindows(img: NativeImage | undefined, custom: boolean): void {
  if (!img || img.isEmpty()) return
  if (process.platform === 'darwin') {
    app.dock?.setIcon(img)
    return
  }
  for (const win of BrowserWindow.getAllWindows()) {
    if (win.isDestroyed()) continue
    setWindowIdentity(win, custom)
    win.setIcon(img)
  }
}

/**
 * Apply a new icon (`png` = a 256×256 PNG data URL) or go back to the original
 * one (`png` = null). `shortcuts` also re-points the Windows shortcuts. Safe to
 * repeat with what is already applied: the app does so at every start, which
 * repairs a shortcut that was recreated, and then nothing visible changes.
 */
export function setAppIcon(png: string | null, shortcuts: boolean): AppIconResult {
  try {
    if (png === null) {
      if (!existsSync(pngPath()) && !existsSync(icoPath())) return { ok: true, shortcuts: 0 }
      const updated = syncShortcuts(null, true)
      rmSync(pngPath(), { force: true })
      rmSync(icoPath(), { force: true })
      applyToWindows(defaultImage(), false)
      return { ok: true, shortcuts: updated }
    }
    if (typeof png !== 'string' || png.length > ICON_IMAGE_MAX * 2 || !png.startsWith('data:image/png;base64,')) {
      return { ok: false, error: 'not-png' }
    }
    const img = nativeImage.createFromDataURL(png)
    if (img.isEmpty()) return { ok: false, error: 'not-png' }
    const bytes = img.toPNG()
    const unchanged = existsSync(pngPath()) && readFileSync(pngPath()).equals(bytes)
    if (!unchanged) {
      writeAtomic(pngPath(), bytes)
      applyToWindows(img, true)
    }
    if (process.platform !== 'win32') return { ok: true, shortcuts: 0 }
    if (!shortcuts && !isPinned()) {
      // Nothing shows the .ico any more: what pointed at it gets the original icon back.
      const updated = syncShortcuts(null, false)
      rmSync(icoPath(), { force: true })
      return { ok: true, shortcuts: updated }
    }
    if (!unchanged || !existsSync(icoPath())) writeIco(img)
    return { ok: true, shortcuts: syncShortcuts(icoPath(), shortcuts) }
  } catch (err) {
    return { ok: false, error: (err as Error).message }
  }
}

export function registerAppIconHandlers(): void {
  ipcMain.handle(IPC.app.setIcon, (_e, png: string | null, shortcuts: boolean) => setAppIcon(png, !!shortcuts))
}
