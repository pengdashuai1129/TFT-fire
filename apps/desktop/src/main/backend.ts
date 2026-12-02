import { app } from 'electron'
import { spawn, type ChildProcessWithoutNullStreams } from 'node:child_process'
import { existsSync } from 'node:fs'
import { join } from 'node:path'
import { createInterface } from 'node:readline'
import type { BackendStatus } from '@tft-fire/protocol'
import { log } from './logging'

type Listener = (status: BackendStatus) => void

interface Handshake {
  port?: number
  token?: string
  protocolVersion?: number
  pid?: number
  error?: string
}

const MAX_RESTARTS = 3

export function resolveCoreDir(): string {
  if (app.isPackaged) return join(process.resourcesPath, 'backend')
  return join(app.getAppPath(), '..', '..', 'services', 'core')
}

export class BackendManager {
  private child: ChildProcessWithoutNullStreams | null = null
  private listeners = new Set<Listener>()
  private status: BackendStatus = { state: 'starting' }
  private restarts = 0
  private stopped = false
  private token: string | null = null

  current(): BackendStatus {
    return this.status
  }

  onStatus(listener: Listener): () => void {
    this.listeners.add(listener)
    return () => this.listeners.delete(listener)
  }

  start(): void {
    if (this.child) return
    this.stopped = false
    this.emit({ state: 'starting' })

    const coreDir = resolveCoreDir()
    const python = this.pythonExecutable(coreDir)
    const args = app.isPackaged ? ['--port', '0'] : ['-m', 'tft_fire', '--port', '0']
    const env: NodeJS.ProcessEnv = {
      ...process.env,
      PYTHONUNBUFFERED: '1',
      PYTHONIOENCODING: 'utf-8',
      TFT_KB_DIR: join(app.getPath('userData'), 'kb', 'active'),
      ...(app.isPackaged ? {} : { PYTHONPATH: join(coreDir, 'src') }),
    }

    log.info(`[backend] spawning ${python} ${args.join(' ')} (cwd=${coreDir})`)
    const child = spawn(python, args, { cwd: coreDir, env, windowsHide: true })
    this.child = child

    const stdout = createInterface({ input: child.stdout })
    stdout.on('line', (line) => this.handleStdout(line))

    const stderr = createInterface({ input: child.stderr })
    stderr.on('line', (line) => log.warn('[core]', line))

    child.on('error', (err) => this.fail(`spawn failed: ${err.message}`))
    child.on('exit', (code, signal) => this.handleExit(code, signal))
  }

  stop(): void {
    this.stopped = true
    this.token = null
    const child = this.child
    this.child = null
    if (child && !child.killed) child.kill()
    this.emit({ state: 'stopped' })
  }

  async postFrame(jpeg: Buffer, ts: string): Promise<boolean> {
    if (!this.status.baseUrl || !this.token) return false
    try {
      const response = await fetch(`${this.status.baseUrl}/v1/frames`, {
        method: 'POST',
        headers: {
          'X-TFT-Token': this.token,
          'Content-Type': 'image/jpeg',
          'X-Frame-Ts': ts,
        },
        body: new Uint8Array(jpeg),
      })
      return response.ok
    } catch {
      return false
    }
  }

  async reloadKb(): Promise<boolean> {
    for (let attempt = 0; attempt < 5; attempt += 1) {
      if (!this.status.baseUrl || !this.token) return false
      try {
        const response = await fetch(`${this.status.baseUrl}/v1/kb/reload`, {
          method: 'POST',
          headers: { 'X-TFT-Token': this.token },
        })
        if (response.ok) return true
      } catch {
        // Core may still be binding its socket; retry below.
      }
      await new Promise((resolve) => setTimeout(resolve, 400))
    }
    return false
  }

  private pythonExecutable(coreDir: string): string {
    if (app.isPackaged) return join(coreDir, 'tft-fire-core.exe')
    const venv = join(coreDir, '.venv', 'Scripts', 'python.exe')
    return existsSync(venv) ? venv : 'python'
  }

  private handleStdout(line: string): void {
    const trimmed = line.trim()
    if (!trimmed.startsWith('{')) {
      if (trimmed) log.info('[core:stdout]', trimmed)
      return
    }

    let handshake: Handshake
    try {
      handshake = JSON.parse(trimmed) as Handshake
    } catch {
      log.info('[core:stdout]', trimmed)
      return
    }

    if (handshake.error) {
      this.fail(handshake.error)
      return
    }
    if (typeof handshake.port !== 'number' || !handshake.token) return

    this.token = handshake.token
    this.restarts = 0
    const baseUrl = `http://127.0.0.1:${handshake.port}`
    this.emit({
      state: 'ready',
      port: handshake.port,
      baseUrl,
      protocolVersion: handshake.protocolVersion,
      pid: handshake.pid,
    })
    log.info(`[backend] ready at ${baseUrl} (pid=${handshake.pid})`)
    void this.probeHealth(baseUrl)
  }

  private async probeHealth(baseUrl: string): Promise<void> {
    for (let attempt = 0; attempt < 40; attempt += 1) {
      try {
        const response = await fetch(`${baseUrl}/health`)
        if (response.ok) {
          const body = (await response.json()) as { version?: string; protocolVersion?: number }
          this.emit({
            ...this.status,
            state: 'ready',
            version: body.version,
            protocolVersion: body.protocolVersion,
          })
          return
        }
      } catch {
        // sidecar may still be starting
      }
      await new Promise((resolve) => setTimeout(resolve, 250))
    }
    log.warn('[backend] health probe timed out; UI will keep retrying')
  }

  private fail(message: string): void {
    log.error('[backend]', message)
    this.emit({ state: 'error', error: message })
  }

  private handleExit(code: number | null, signal: NodeJS.Signals | null): void {
    this.child = null
    if (this.stopped) {
      this.emit({ state: 'stopped' })
      return
    }
    if (this.restarts >= MAX_RESTARTS) {
      this.fail(`backend exited (code=${code}, signal=${signal})`)
      return
    }
    this.restarts += 1
    this.emit({
      state: 'error',
      error: `backend exited, restarting (${this.restarts}/${MAX_RESTARTS})`,
    })
    setTimeout(() => {
      if (!this.stopped) this.start()
    }, 1000 * this.restarts)
  }

  private emit(status: BackendStatus): void {
    this.status = status
    for (const listener of this.listeners) listener(status)
  }
}
