import type { CaptureResult } from '@tft-fire/protocol'
import type { BackendManager } from './backend'
import { captureSources } from './capture'
import type { ConfigStore } from './config/store'
import { log } from './logging'

/**
 * V1 capture loop: low-frequency desktopCapturer thumbnails posted to Core.
 * It intentionally keeps a single in-flight frame (queue depth 1). A faster
 * getUserMedia/dxcam path can replace it later without touching the API.
 */
export class CaptureLoop {
  private timer: NodeJS.Timeout | null = null
  private busy = false
  private frames = 0

  constructor(
    private readonly backend: BackendManager,
    private readonly config: ConfigStore,
    private readonly onFrame: (frame: CaptureResult) => void
  ) {}

  start(): void {
    if (this.timer) return
    const fps = Math.max(1, Math.min(10, this.config.get().capture.fps))
    this.timer = setInterval(() => void this.tick(), Math.max(100, Math.round(1000 / fps)))
    this.timer.unref?.()
    void this.tick()
    log.info(`[capture] started at ${fps} fps`)
  }

  stop(): void {
    if (this.timer) {
      clearInterval(this.timer)
      this.timer = null
    }
  }

  private async tick(): Promise<void> {
    if (this.busy) return
    this.busy = true
    try {
      // V1 captures the primary screen; window capture (WGC) is a later optimization.
      const sources = await captureSources(['screen'])
      const source = sources.find((item) => item.id.startsWith('screen:')) ?? sources[0]
      if (!source) return

      const image = source.thumbnail
      const size = image.getSize()
      if (size.width === 0 || size.height === 0) {
        log.warn('[capture] empty thumbnail; source may be minimized or protected')
        return
      }

      const jpeg = image.toJPEG(70)
      const ts = new Date().toISOString()
      const accepted = await this.backend.postFrame(jpeg, ts)
      this.frames += 1

      this.onFrame({
        id: source.id,
        name: source.name,
        dataUrl: `data:image/jpeg;base64,${jpeg.toString('base64')}`,
        width: size.width,
        height: size.height,
        sourceType: source.id.startsWith('window:') ? 'window' : 'screen',
        capturedAt: Date.now(),
      })

      if (this.frames % 30 === 0) {
        log.info(`[capture] ${this.frames} frames (backend ${accepted ? 'ok' : 'unavailable'})`)
      }
    } catch (error) {
      log.warn('[capture] frame failed', error)
    } finally {
      this.busy = false
    }
  }
}
