import { BrowserWindow } from 'electron'
import { join } from 'node:path'

export const PRELOAD_PATH = join(__dirname, '../preload/index.js')

export function loadPage(win: BrowserWindow, page: string): void {
  const base = process.env['ELECTRON_RENDERER_URL']
  if (base) {
    void win.loadURL(`${base}/${page}`)
  } else {
    void win.loadFile(join(__dirname, '../renderer', page))
  }
}
