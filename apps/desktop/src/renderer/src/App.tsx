import { useCallback, useEffect, useState } from 'react'
import type { AppInfo, BackendStatus, CaptureResult, KbStatus } from '@tft-fire/protocol'
import { useBackendBridge, useBackendStore } from './stores/backend'

const stateLabel: Record<BackendStatus['state'], string> = {
  starting: '启动中',
  ready: '已连接',
  error: '异常',
  stopped: '已停止',
}

export function App() {
  const status = useBackendStore((state) => state.status)
  const [info, setInfo] = useState<AppInfo | null>(null)
  const [preview, setPreview] = useState<CaptureResult | null>(null)
  const [overlayVisible, setOverlayVisible] = useState(true)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [kb, setKb] = useState<KbStatus | null>(null)
  const [kbBusy, setKbBusy] = useState(false)

  useBackendBridge()

  useEffect(() => {
    void window.tftfire.getAppInfo().then(setInfo)
    void window.tftfire.getKbStatus().then(setKb)
    return window.tftfire.onCaptureFrame(setPreview)
  }, [])

  const refresh = useCallback(async () => {
    setBusy(true)
    setError(null)
    try {
      const [, nextInfo] = await Promise.all([
        useBackendStore.getState().refresh(),
        window.tftfire.getAppInfo(),
      ])
      setInfo(nextInfo)
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setBusy(false)
    }
  }, [])

  const capture = useCallback(async () => {
    setBusy(true)
    setError(null)
    try {
      setPreview(await window.tftfire.capturePreview())
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setBusy(false)
    }
  }, [])

  const toggleOverlay = useCallback(async () => {
    setOverlayVisible(await window.tftfire.toggleOverlay())
  }, [])

  const checkKb = useCallback(async () => {
    setKbBusy(true)
    setError(null)
    try {
      setKb(await window.tftfire.checkKbUpdate())
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err))
    } finally {
      setKbBusy(false)
    }
  }, [])

  return (
    <div className="app">
      <header>
        <div>
          <h1>TFT-fire</h1>
          <p className="subtitle">只读、只建议、不替用户操作</p>
        </div>
        <span className={`badge state-${status.state}`}>{stateLabel[status.state]}</span>
      </header>

      <section className="grid">
        <article className="card">
          <h2>后端（Python sidecar）</h2>
          <dl>
            <div>
              <dt>状态</dt>
              <dd>{stateLabel[status.state]}</dd>
            </div>
            <div>
              <dt>地址</dt>
              <dd>{status.baseUrl ?? '—'}</dd>
            </div>
            <div>
              <dt>版本</dt>
              <dd>{status.version ?? '—'}</dd>
            </div>
            <div>
              <dt>协议</dt>
              <dd>{status.protocolVersion ? `v${status.protocolVersion}` : '—'}</dd>
            </div>
            <div>
              <dt>PID</dt>
              <dd>{status.pid ?? '—'}</dd>
            </div>
          </dl>
          {status.error && <p className="error">{status.error}</p>}
        </article>

        <article className="card">
          <h2>应用</h2>
          <dl>
            <div>
              <dt>App</dt>
              <dd>{info?.version ?? '—'}</dd>
            </div>
            <div>
              <dt>Electron</dt>
              <dd>{info?.electron ?? '—'}</dd>
            </div>
          </dl>
          <p className="hint">识别管线将在后续里程碑接入。</p>
        </article>

        <article className="card">
          <h2>知识库（KB）</h2>
          <dl>
            <div>
              <dt>本地版本</dt>
              <dd>{kb?.installedVersion ?? '—'}</dd>
            </div>
            <div>
              <dt>远端版本</dt>
              <dd>{kb?.remoteVersion ?? '—'}</dd>
            </div>
            <div>
              <dt>Set / Patch</dt>
              <dd>
                {kb?.setNumber ?? '—'} / {kb?.gamePatch ?? '—'}
              </dd>
            </div>
            <div>
              <dt>数据时间</dt>
              <dd>{kb?.dataUpdatedAt ? new Date(kb.dataUpdatedAt).toLocaleString() : '—'}</dd>
            </div>
            <div>
              <dt>上次检查</dt>
              <dd>{kb?.lastCheckedAt ? new Date(kb.lastCheckedAt).toLocaleTimeString() : '—'}</dd>
            </div>
          </dl>
          {kb?.error && <p className="error">{kb.error}</p>}
          <p className="hint">
            {kb?.manifestUrl
              ? `更新源：${kb.manifestUrl}`
              : '未配置更新地址（config.json 的 kb.manifestUrl 或 TFT_KB_MANIFEST_URL）'}
          </p>
        </article>
      </section>

      <section className="actions">
        <button onClick={() => void refresh()} disabled={busy}>
          刷新状态
        </button>
        <button onClick={() => void capture()} disabled={busy}>
          截屏预览
        </button>
        <button className="secondary" onClick={() => void toggleOverlay()}>
          {overlayVisible ? '隐藏悬浮窗' : '显示悬浮窗'}
        </button>
        <button className="secondary" onClick={() => void checkKb()} disabled={kbBusy}>
          {kbBusy ? '检查中…' : '检查知识库更新'}
        </button>
      </section>

      {error && <p className="error">{error}</p>}

      <section className="card preview">
        <h2>截屏预览</h2>
        {preview ? (
          <>
            <img src={preview.dataUrl} alt="screen preview" />
            <p className="hint">
              实时 · {preview.name} · {preview.width}×{preview.height} ·{' '}
              {new Date(preview.capturedAt).toLocaleTimeString()}
            </p>
          </>
        ) : (
          <p className="hint">点击「截屏预览」截取当前主屏的一帧。</p>
        )}
      </section>
    </div>
  )
}
