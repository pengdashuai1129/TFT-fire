// Wire types are generated from services/core pydantic models.
// Run `npm run protocol:gen` after changing a backend schema.
export type {
  ErrorPayload,
  FrameAckResponse,
  HealthResponse,
  HeartbeatPayload,
  KbStatusResponse,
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

export interface KbStatus {
  installedVersion: number | null
  remoteVersion: number | null
  setNumber: number | null
  gamePatch: string | null
  dataUpdatedAt: string | null
  manifestUrl: string | null
  lastCheckedAt: string | null
  checking: boolean
  error: string | null
}

export const IPC = {
  backendGet: 'backend:get-status',
  backendStatus: 'backend:status',
  capturePreview: 'capture:preview',
  captureFrame: 'capture:frame',
  overlayToggle: 'overlay:toggle',
  overlayVisible: 'overlay:visible',
  appInfo: 'app:info',
  kbStatus: 'kb:get-status',
  kbCheck: 'kb:check',
} as const

export type IpcChannel = (typeof IPC)[keyof typeof IPC]

export interface TftFireApi {
  getBackendStatus(): Promise<BackendStatus>
  onBackendStatus(cb: (status: BackendStatus) => void): () => void
  capturePreview(): Promise<CaptureResult>
  onCaptureFrame(cb: (frame: CaptureResult) => void): () => void
  toggleOverlay(): Promise<boolean>
  getAppInfo(): Promise<AppInfo>
  getKbStatus(): Promise<KbStatus>
  checkKbUpdate(): Promise<KbStatus>
}
