import { desktopCapturer } from 'electron'
import type { CaptureResult } from '@tft-fire/protocol'

const GAME_WINDOW_PATTERN = /league of legends|teamfight tactics|云顶之弈|英雄联盟/i

/**
 * M0 capture: a single frame, preferring the game window over the full screen.
 * The continuous capture loop will replace this and use the configured source.
 */
export async function capturePreview(): Promise<CaptureResult> {
  const sources = await desktopCapturer.getSources({
    types: ['screen', 'window'],
    thumbnailSize: { width: 1280, height: 720 },
    fetchWindowIcons: false,
  })

  const gameWindow = sources.find(
    (source) => source.id.startsWith('window:') && GAME_WINDOW_PATTERN.test(source.name)
  )
  const primaryScreen = sources.find((source) => source.id.startsWith('screen:'))
  const source = gameWindow ?? primaryScreen ?? sources[0]

  if (!source) throw new Error('no capture source found')

  const image = source.thumbnail
  const size = image.getSize()
  const sourceType: CaptureResult['sourceType'] = source.id.startsWith('window:')
    ? 'window'
    : 'screen'

  return {
    id: source.id,
    name: source.name,
    dataUrl: image.toDataURL(),
    width: size.width,
    height: size.height,
    sourceType,
    capturedAt: Date.now(),
  }
}
