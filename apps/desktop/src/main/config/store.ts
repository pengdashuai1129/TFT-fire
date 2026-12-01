import { app } from 'electron'
import { existsSync, mkdirSync, readFileSync, renameSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { log } from '../logging'
import { AppConfigSchema, CONFIG_SCHEMA_VERSION, type AppConfig } from './schema'

function migrate(raw: unknown): AppConfig {
  if (!raw || typeof raw !== 'object') return AppConfigSchema.parse({})

  const value = { ...(raw as Record<string, unknown>) }
  if (typeof value.schemaVersion !== 'number') {
    // v0 (pre-versioned config) -> v1
    value.schemaVersion = CONFIG_SCHEMA_VERSION
  }
  return AppConfigSchema.parse(value)
}

export class ConfigStore {
  private config: AppConfig

  constructor() {
    this.config = AppConfigSchema.parse({})
    this.load()
  }

  get(): AppConfig {
    return this.config
  }

  update(patch: Partial<AppConfig>): AppConfig {
    this.config = AppConfigSchema.parse({ ...this.config, ...patch })
    this.trySave()
    return this.config
  }

  private filePath(): string {
    return join(app.getPath('userData'), 'config.json')
  }

  private load(): void {
    const file = this.filePath()
    if (!existsSync(file)) {
      this.trySave()
      return
    }

    try {
      const raw = JSON.parse(readFileSync(file, 'utf-8')) as unknown
      this.config = migrate(raw)
    } catch (error) {
      log.error('[config] failed to read config, falling back to defaults', error)
      this.config = AppConfigSchema.parse({})
    }
    this.trySave()
  }

  private trySave(): void {
    try {
      this.save()
    } catch (error) {
      // A read-only profile must not take down a read-only coaching overlay.
      log.error('[config] failed to write config', error)
    }
  }

  private save(): void {
    const file = this.filePath()
    mkdirSync(dirname(file), { recursive: true })
    const temp = `${file}.tmp`
    writeFileSync(temp, JSON.stringify(this.config, null, 2), 'utf-8')
    renameSync(temp, file)
  }
}
