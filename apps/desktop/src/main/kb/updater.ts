import { app } from 'electron'
import { createHash } from 'node:crypto'
import {
  cpSync,
  existsSync,
  mkdirSync,
  readFileSync,
  renameSync,
  rmSync,
  writeFileSync,
} from 'node:fs'
import { dirname, join, resolve, sep } from 'node:path'
import type { KbStatus } from '@tft-fire/protocol'
import type { BackendManager } from '../backend'
import type { ConfigStore } from '../config/store'
import { log } from '../logging'

interface ManifestFile {
  path: string
  size: number
  sha256: string
}

interface KbManifest {
  schemaVersion: number
  kbVersion: number
  setNumber?: number
  gamePatch?: string | null
  dataUpdatedAt?: string | null
  basePath?: string
  files: ManifestFile[]
}

const KB_SCHEMA_VERSION = 1

export class KbUpdater {
  private timer: NodeJS.Timeout | null = null
  private checking = false
  private remoteVersion: number | null = null
  private lastCheckedAt: string | null = null
  private error: string | null = null

  constructor(
    private readonly backend: BackendManager,
    private readonly config: ConfigStore
  ) {}

  start(): void {
    void this.startAsync()
  }

  stop(): void {
    if (this.timer) {
      clearInterval(this.timer)
      this.timer = null
    }
  }

  async check(manual = false): Promise<KbStatus> {
    if (this.checking) return this.status()

    this.checking = true
    this.lastCheckedAt = new Date().toISOString()
    try {
      const url = this.manifestUrl()
      if (!url) {
        this.error = '未配置 KB 更新地址'
        return this.status()
      }

      const remote = await this.fetchManifest(url)
      this.remoteVersion = remote.kbVersion
      this.error = null

      const installed = this.installedManifest()
      const installedVersion = installed?.kbVersion ?? null
      if (installedVersion === null || remote.kbVersion > installedVersion) {
        if (!manual && !this.config.get().kb.autoUpdate) return this.status()
        await this.downloadAndSwap(url, remote)
        const reloaded = await this.backend.reloadKb()
        if (!reloaded) log.warn('[kb] Core reload failed; it will read the new KB on next start')
        log.info(`[kb] updated to ${remote.kbVersion}`)
      }
      return this.status()
    } catch (error) {
      this.error = error instanceof Error ? error.message : String(error)
      log.error('[kb] update failed', error)
      return this.status()
    } finally {
      this.checking = false
    }
  }

  status(): KbStatus {
    const installed = this.installedManifest()
    return {
      installedVersion: installed?.kbVersion ?? null,
      remoteVersion: this.remoteVersion,
      setNumber: installed?.setNumber ?? null,
      gamePatch: installed?.gamePatch ?? null,
      dataUpdatedAt: installed?.dataUpdatedAt ?? null,
      manifestUrl: this.manifestUrl(),
      lastCheckedAt: this.lastCheckedAt,
      checking: this.checking,
      error: this.error,
    }
  }

  private async startAsync(): Promise<void> {
    const copied = this.ensureBaseline()
    if (copied) {
      const reloaded = await this.backend.reloadKb()
      if (!reloaded) log.warn('[kb] baseline copied but Core reload failed')
    }
    await this.check(false)

    const minutes = Math.max(5, this.config.get().kb.checkIntervalMinutes)
    this.timer = setInterval(() => void this.check(false), minutes * 60_000)
    this.timer.unref?.()
  }

  private manifestUrl(): string | null {
    return this.config.get().kb.manifestUrl ?? process.env.TFT_KB_MANIFEST_URL ?? null
  }

  private root(): string {
    return join(app.getPath('userData'), 'kb')
  }

  private activeDir(): string {
    return join(this.root(), 'active')
  }

  private previousDir(): string {
    return join(this.root(), 'previous')
  }

  private stagingDir(version: number): string {
    return join(this.root(), 'staging', String(version))
  }

  private installedManifest(): KbManifest | null {
    try {
      const path = join(this.activeDir(), 'manifest.json')
      if (!existsSync(path)) return null
      return JSON.parse(readFileSync(path, 'utf-8')) as KbManifest
    } catch {
      return null
    }
  }

  private ensureBaseline(): boolean {
    if (existsSync(join(this.activeDir(), 'manifest.json'))) return false

    const baseline = this.baselineDir()
    if (!existsSync(join(baseline, 'manifest.json'))) {
      log.warn(`[kb] no baseline KB at ${baseline}`)
      return false
    }

    rmSync(this.activeDir(), { recursive: true, force: true })
    mkdirSync(dirname(this.activeDir()), { recursive: true })
    cpSync(baseline, this.activeDir(), { recursive: true })
    log.info(`[kb] installed baseline from ${baseline}`)
    return true
  }

  private baselineDir(): string {
    if (app.isPackaged) return join(process.resourcesPath, 'kb-baseline')

    const distManifest = join(app.getAppPath(), '..', '..', 'dist', 'kb', 'manifest.json')
    if (existsSync(distManifest)) {
      try {
        const manifest = JSON.parse(readFileSync(distManifest, 'utf-8')) as Partial<KbManifest>
        if (typeof manifest.kbVersion === 'number') {
          return join(dirname(distManifest), String(manifest.kbVersion))
        }
      } catch {
        // fall through to the rules-only dev baseline
      }
    }
    return join(app.getAppPath(), 'resources', 'kb-baseline')
  }

  private async fetchManifest(url: string): Promise<KbManifest> {
    const response = await fetch(url, { cache: 'no-store' })
    if (!response.ok) throw new Error(`manifest HTTP ${response.status}`)
    const data = (await response.json()) as Partial<KbManifest>
    if (data.schemaVersion !== KB_SCHEMA_VERSION) throw new Error('unsupported KB schemaVersion')
    if (typeof data.kbVersion !== 'number' || !Array.isArray(data.files)) {
      throw new Error('invalid KB manifest')
    }
    for (const file of data.files) {
      if (
        !file ||
        typeof file.path !== 'string' ||
        typeof file.size !== 'number' ||
        typeof file.sha256 !== 'string'
      ) {
        throw new Error('invalid KB manifest file entry')
      }
    }
    return data as KbManifest
  }

  private async downloadAndSwap(url: string, manifest: KbManifest): Promise<void> {
    const staging = this.stagingDir(manifest.kbVersion)
    rmSync(staging, { recursive: true, force: true })
    mkdirSync(staging, { recursive: true })

    const basePath = (manifest.basePath ?? '').replace(/\\/g, '/').replace(/^\/+|\/+$/g, '')
    if (basePath.split('/').includes('..')) throw new Error('unsafe KB basePath')
    const prefix = basePath ? `${basePath}/` : ''

    for (const file of manifest.files) {
      const target = this.safeJoin(staging, file.path)
      const response = await fetch(new URL(prefix + file.path, url).toString(), {
        cache: 'no-store',
      })
      if (!response.ok) throw new Error(`download ${file.path}: HTTP ${response.status}`)
      const buffer = Buffer.from(await response.arrayBuffer())
      if (buffer.byteLength !== file.size) throw new Error(`size mismatch: ${file.path}`)
      const hash = createHash('sha256').update(buffer).digest('hex')
      if (hash !== file.sha256) throw new Error(`sha256 mismatch: ${file.path}`)
      mkdirSync(dirname(target), { recursive: true })
      writeFileSync(target, buffer)
    }

    writeFileSync(join(staging, 'manifest.json'), JSON.stringify(manifest, null, 2) + '\n', 'utf-8')

    const active = this.activeDir()
    const previous = this.previousDir()
    rmSync(previous, { recursive: true, force: true })
    if (existsSync(active)) renameSync(active, previous)
    try {
      renameSync(staging, active)
    } catch (error) {
      if (existsSync(previous) && !existsSync(active)) renameSync(previous, active)
      throw error
    }
  }

  private safeJoin(root: string, relative: string): string {
    const normalized = relative.replace(/\\/g, '/')
    if (normalized.startsWith('/') || normalized.split('/').includes('..')) {
      throw new Error(`unsafe KB path: ${relative}`)
    }
    const base = resolve(root)
    const target = resolve(base, normalized)
    if (target !== base && !target.startsWith(base + sep))
      throw new Error(`unsafe KB path: ${relative}`)
    return target
  }
}
