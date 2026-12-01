import type { BackendStatus } from '@tft-fire/protocol'
import { useBackendBridge, useBackendStore } from './stores/backend'
import './overlay.css'

const labels: Record<BackendStatus['state'], string> = {
  starting: '启动中',
  ready: '已连接',
  error: '未连接',
  stopped: '已停止',
}

export function OverlayApp() {
  const status = useBackendStore((state) => state.status)

  useBackendBridge()

  return (
    <div className={`overlay-card state-${status.state}`}>
      <div className="overlay-row">
        <span className="dot" />
        <strong>TFT-fire</strong>
        <span className="overlay-state">{labels[status.state]}</span>
      </div>
      <p className="overlay-hint">
        {status.state === 'ready'
          ? `识别核心运行中${status.baseUrl ? ` · ${status.baseUrl}` : ''}`
          : '等待识别核心启动…'}
      </p>
    </div>
  )
}
