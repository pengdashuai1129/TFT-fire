import { log } from '../logging'

export function installCrashHandlers(): void {
  process.on('uncaughtException', (error) => {
    log.error('[crash] uncaughtException', error)
  })

  process.on('unhandledRejection', (reason) => {
    log.error('[crash] unhandledRejection', reason)
  })

  log.info(
    `[startup] TFT-fire ${process.versions.electron ? `electron ${process.versions.electron}` : ''}`
  )
}
