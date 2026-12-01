import { app } from 'electron'
import { join } from 'node:path'
import log from 'electron-log/main'

export function configureLogging(): void {
  log.initialize()
  log.transports.file.resolvePathFn = () => join(app.getPath('userData'), 'logs', 'main.log')
  log.transports.file.level = 'info'
  log.transports.console.level = 'debug'
  log.errorHandler.startCatching({ showDialog: false })
}

export { log }
