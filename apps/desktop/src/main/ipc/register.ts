import { ipcMain } from 'electron'
import { IPC, type AppInfo, type CaptureResult, type KbStatus } from '@tft-fire/protocol'
import type { BackendManager } from '../backend'
import { capturePreview } from '../capture'

export interface IpcContext {
  backend: BackendManager
  toggleOverlay: () => boolean
  appVersion: () => string
  getKbStatus: () => KbStatus
  checkKb: () => Promise<KbStatus>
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

  ipcMain.handle(IPC.kbStatus, (): KbStatus => context.getKbStatus())

  ipcMain.handle(IPC.kbCheck, (): Promise<KbStatus> => context.checkKb())
}
