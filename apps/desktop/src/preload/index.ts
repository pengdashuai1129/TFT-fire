import { contextBridge, ipcRenderer } from 'electron'
import {
  IPC,
  type AppInfo,
  type BackendStatus,
  type CaptureResult,
  type TftFireApi,
} from '@tft-fire/protocol'

const api: TftFireApi = {
  getBackendStatus: () => ipcRenderer.invoke(IPC.backendGet) as Promise<BackendStatus>,

  onBackendStatus: (callback) => {
    const listener = (_event: unknown, status: BackendStatus) => callback(status)
    ipcRenderer.on(IPC.backendStatus, listener)
    return () => ipcRenderer.removeListener(IPC.backendStatus, listener)
  },

  capturePreview: () => ipcRenderer.invoke(IPC.capturePreview) as Promise<CaptureResult>,

  toggleOverlay: () => ipcRenderer.invoke(IPC.overlayToggle) as Promise<boolean>,

  getAppInfo: () => ipcRenderer.invoke(IPC.appInfo) as Promise<AppInfo>,
}

contextBridge.exposeInMainWorld('tftfire', api)
