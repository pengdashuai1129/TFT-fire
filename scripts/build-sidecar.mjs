import { spawnSync } from 'node:child_process'
import { existsSync, rmSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const coreDir = join(root, 'services', 'core')
const venvPython = join(coreDir, '.venv', 'Scripts', 'python.exe')
const python = existsSync(venvPython) ? venvPython : 'python'

rmSync(join(coreDir, 'dist', 'tft-fire-core'), { recursive: true, force: true })

const args = [
  '-m',
  'PyInstaller',
  '--noconfirm',
  '--clean',
  '--onedir',
  '--name',
  'tft-fire-core',
  '--distpath',
  join(coreDir, 'dist'),
  '--workpath',
  join(coreDir, 'build'),
  '--specpath',
  join(coreDir, 'build'),
  '--paths',
  join(coreDir, 'src'),
  '--collect-submodules',
  'uvicorn',
  '--collect-submodules',
  'websockets',
  '--hidden-import',
  'uvicorn.logging',
  '--hidden-import',
  'uvicorn.loops.auto',
  '--hidden-import',
  'uvicorn.protocols.http.auto',
  '--hidden-import',
  'uvicorn.protocols.websockets.auto',
  '--hidden-import',
  'uvicorn.lifespan.on',
  join(coreDir, 'entrypoint.py'),
]

const result = spawnSync(python, args, {
  cwd: coreDir,
  env: { ...process.env, PYTHONPATH: join(coreDir, 'src') },
  stdio: 'inherit',
})

if (result.status !== 0) {
  console.error('sidecar build failed')
  process.exit(result.status ?? 1)
}

console.log(`sidecar: ${join(coreDir, 'dist', 'tft-fire-core')}`)
