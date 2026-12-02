import { app, BrowserWindow, Tray } from 'electron'
import { join } from 'node:path'
import { IPC } from '@tft-fire/protocol'
import { BackendManager, resolveCoreDir } from './backend'
import { CaptureLoop } from './capture-loop'
import { ConfigStore } from './config/store'
import { installCrashHandlers } from './diagnostics/crash'
import { registerIpc } from './ipc/register'
import { KbUpdater } from './kb/updater'
import { configureLogging, log } from './logging'
import { runPreflight } from './preflight'
import { createTray } from './tray/tray'
import { createMainWindow } from './windows/main-window'
import { createOverlayWindow } from './windows/overlay-window'

app.setName('TFT-fire')
// TFT_USER_DATA_DIR also enables a portable/dev profile.
app.setPath('userData', process.env.TFT_USER_DATA_DIR ?? join(app.getPath('appData'), 'TFT-fire'))
app.setAppUserModelId('com.tftfire.desktop')

configureLogging()
installCrashHandlers()

const backend = new BackendManager()
const configStore = new ConfigStore()
const kbUpdater = new KbUpdater(backend, configStore)
const captureLoop = new CaptureLoop(backend, configStore, (frame) => {
  for (const win of BrowserWindow.getAllWindows()) {
    if (!win.isDestroyed()) win.webContents.send(IPC.captureFrame, frame)
  }
})

let mainWindow: BrowserWindow | null = null
let overlayWindow: BrowserWindow | null = null
let tray: Tray | null = null
let quitting = false
let kbStarted = false

function attachMainWindow(win: BrowserWindow): void {
  win.on('close', (event) => {
    if (quitting) return
    event.preventDefault()
    win.hide()
  })
  win.on('closed', () => {
    mainWindow = null
  })
}

function attachOverlayWindow(win: BrowserWindow): void {
  win.on('closed', () => {
    overlayWindow = null
  })
}

function showMainWindow(): void {
  if (!mainWindow || mainWindow.isDestroyed()) {
    mainWindow = createMainWindow()
    attachMainWindow(mainWindow)
  }
  if (mainWindow.isMinimized()) mainWindow.restore()
  mainWindow.show()
  mainWindow.focus()
}

function toggleOverlay(): boolean {
  if (!overlayWindow || overlayWindow.isDestroyed()) {
    overlayWindow = createOverlayWindow()
    attachOverlayWindow(overlayWindow)
    overlayWindow.showInactive()
    configStore.update({ overlay: { visible: true } })
    return true
  }

  const visible = overlayWindow.isVisible()
  if (visible) overlayWindow.hide()
  else overlayWindow.showInactive()
  configStore.update({ overlay: { visible: !visible } })
  return !visible
}

function quit(): void {
  quitting = true
  app.quit()
}

const gotLock = app.requestSingleInstanceLock()

if (!gotLock) {
  app.quit()
} else {
  app.on('second-instance', showMainWindow)

  app.whenReady().then(() => {
    registerIpc({
      backend,
      toggleOverlay,
      appVersion: () => app.getVersion(),
      getKbStatus: () => kbUpdater.status(),
      checkKb: () => kbUpdater.check(true),
    })

    const preflight = runPreflight(resolveCoreDir())
    if (!preflight.ok) log.warn('[startup] preflight issues', preflight.issues)

    mainWindow = createMainWindow()
    attachMainWindow(mainWindow)

    overlayWindow = createOverlayWindow()
    attachOverlayWindow(overlayWindow)
    if (!configStore.get().overlay.visible) overlayWindow.hide()

    tray = createTray({ showMain: showMainWindow, toggleOverlay: () => void toggleOverlay(), quit })
    tray?.on('double-click', showMainWindow)

    backend.onStatus((status) => {
      for (const win of BrowserWindow.getAllWindows()) {
        if (!win.isDestroyed()) win.webContents.send(IPC.backendStatus, status)
      }
      if (status.state === 'ready' && !kbStarted) {
        kbStarted = true
        kbUpdater.start()
        captureLoop.start()
      }
    })

    backend.start()

    app.on('activate', showMainWindow)
  })

  app.on('before-quit', () => {
    quitting = true
    captureLoop.stop()
    kbUpdater.stop()
    backend.stop()
  })

  // Tray app: closing windows must not terminate the process.
  app.on('window-all-closed', () => {
    if (!tray?.isDestroyed()) {
      log.info('[app] all windows closed; staying in tray')
      return
    }
    app.quit()
  })
}
