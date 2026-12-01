import { app } from 'electron'
import { existsSync } from 'node:fs'
import { join } from 'node:path'
import { log } from './logging'

export interface PreflightResult {
  ok: boolean
  issues: string[]
}

export function runPreflight(coreDir: string): PreflightResult {
  const issues: string[] = []

  if (app.isPackaged) {
    const binary = join(coreDir, 'tft-fire-core.exe')
    if (!existsSync(binary)) issues.push(`backend binary missing: ${binary}`)
  } else {
    const venvPython = join(coreDir, '.venv', 'Scripts', 'python.exe')
    if (!existsSync(venvPython)) {
      issues.push(`Python venv missing: ${venvPython} (run "npm run setup:py")`)
    }
  }

  if (issues.length > 0) {
    log.warn('[preflight] issues detected', issues)
  } else {
    log.info('[preflight] ok')
  }

  return { ok: issues.length === 0, issues }
}
