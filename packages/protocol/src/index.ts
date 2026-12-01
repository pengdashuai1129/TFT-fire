// Wire types are generated from services/core pydantic models.
// Run `npm run protocol:gen` after changing a backend schema.
export type {
  ErrorPayload,
  FrameAckResponse,
  HealthResponse,
  HeartbeatPayload,
  StateSnapshot,
  SuggestionsResponse,
  WsEnvelope,
} from './generated'

export type BackendState = 'starting' | 'ready' | 'error' | 'stopped'

export interface BackendStatus {
  state: BackendState
  port?: number
  baseUrl?: string
  version?: string
  protocolVersion?: number
  pid?: number
  error?: string
}

export interface AppInfo {
  version: string
  electron: string
  backend: BackendStatus
}

export interface CaptureResult {
  id: string
  name: string
  dataUrl: string
  width: number
  height: number
  sourceType: 'screen' | 'window'
  capturedAt: number
}

export const IPC = {
  backendGet: 'backend:get-status',
  backendStatus: 'backend:status',
  capturePreview: 'capture:preview',
  overlayToggle: 'overlay:toggle',
  overlayVisible: 'overlay:visible',
  appInfo: 'app:info',
} as const

export type IpcChannel = (typeof IPC)[keyof typeof IPC]

export interface TftFireApi {
  getBackendStatus(): Promise<BackendStatus>
  onBackendStatus(cb: (status: BackendStatus) => void): () => void
  capturePreview(): Promise<CaptureResult>
  toggleOverlay(): Promise<boolean>
  getAppInfo(): Promise<AppInfo>
}
