import { BrowserWindow } from 'electron'
import { loadPage, PRELOAD_PATH } from './paths'

export function createMainWindow(): BrowserWindow {
  const win = new BrowserWindow({
    width: 980,
    height: 720,
    minWidth: 760,
    minHeight: 560,
    show: false,
    title: 'TFT-fire',
    backgroundColor: '#0f1115',
    webPreferences: {
      preload: PRELOAD_PATH,
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
  })

  win.once('ready-to-show', () => win.show())
  loadPage(win, 'index.html')
  return win
}
