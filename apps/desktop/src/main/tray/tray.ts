import { app, Menu, nativeImage, Tray } from 'electron'
import { join } from 'node:path'
import { log } from '../logging'

export interface TrayActions {
  showMain: () => void
  toggleOverlay: () => void
  quit: () => void
}

function iconPath(): string {
  return app.isPackaged
    ? join(process.resourcesPath, 'icon.png')
    : join(app.getAppPath(), 'resources', 'icon.png')
}

export function createTray(actions: TrayActions): Tray | null {
  const image = nativeImage.createFromPath(iconPath())
  if (image.isEmpty()) {
    log.warn(`[tray] icon missing at ${iconPath()}; tray will be invisible`)
  }

  const tray = new Tray(image)
  tray.setToolTip('TFT-fire')
  tray.setContextMenu(
    Menu.buildFromTemplate([
      { label: '显示主窗口', click: actions.showMain },
      { label: '显示/隐藏悬浮窗', click: actions.toggleOverlay },
      { type: 'separator' },
      { label: '退出', click: actions.quit },
    ])
  )
  tray.on('click', actions.showMain)
  return tray
}
