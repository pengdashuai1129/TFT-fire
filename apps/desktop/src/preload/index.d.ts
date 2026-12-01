import type { TftFireApi } from '@tft-fire/protocol'

declare global {
  interface Window {
    tftfire: TftFireApi
  }
}

export {}
