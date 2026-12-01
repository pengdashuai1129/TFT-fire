import { ipcMain } from 'electron'
import { IPC, type AppInfo, type CaptureResult } from '@tft-fire/protocol'
import type { BackendManager } from '../backend'
import { capturePreview } from '../capture'

export interface IpcContext {
  backend: BackendManager
  toggleOverlay: () => boolean
  appVersion: () => string
}

export function registerIpc(context: IpcContext): void {
  ipcMain.handle(IPC.backendGet, () => context.backend.current())

  ipcMain.handle(IPC.appInfo, (): AppInfo => ({
    version: context.appVersion(),
    electron: process.versions.electron,
    backend: context.backend.current(),
  }))

  ipcMain.handle(IPC.capturePreview, (): Promise<CaptureResult> => capturePreview())

  ipcMain.handle(IPC.overlayToggle, (): boolean => context.toggleOverlay())
}
