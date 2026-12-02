import { desktopCapturer, type DesktopCapturerSource } from 'electron'
import type { CaptureResult } from '@tft-fire/protocol'

const GAME_WINDOW_PATTERN = /league of legends|teamfight tactics|云顶之弈|英雄联盟/i

export function pickSource(sources: DesktopCapturerSource[]): DesktopCapturerSource | undefined {
  const gameWindow = sources.find(
    (source) => source.id.startsWith('window:') && GAME_WINDOW_PATTERN.test(source.name)
  )
  const primaryScreen = sources.find((source) => source.id.startsWith('screen:'))
  return gameWindow ?? primaryScreen ?? sources[0]
}

export async function captureSources(
  types: Array<'screen' | 'window'> = ['screen', 'window']
): Promise<DesktopCapturerSource[]> {
  return desktopCapturer.getSources({
    types,
    thumbnailSize: { width: 1280, height: 720 },
    fetchWindowIcons: false,
  })
}

/**
 * M0 capture: a single frame, preferring the game window over the full screen.
 * The continuous capture loop will replace this and use the configured source.
 */
export async function capturePreview(): Promise<CaptureResult> {
  const sources = await captureSources()
  const source = pickSource(sources)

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
