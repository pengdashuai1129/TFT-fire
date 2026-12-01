import { spawn } from 'node:child_process'
import { existsSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const coreDir = join(root, 'services', 'core')
const venvPython = join(coreDir, '.venv', 'Scripts', 'python.exe')
const python = existsSync(venvPython) ? venvPython : 'python'

const args = ['-m', 'tft_fire', '--port', '8765', ...process.argv.slice(2)]

const child = spawn(python, args, {
  cwd: coreDir,
  env: {
    ...process.env,
    PYTHONPATH: join(coreDir, 'src'),
    PYTHONUNBUFFERED: '1',
    PYTHONIOENCODING: 'utf-8',
  },
  stdio: 'inherit',
})

child.on('error', (err) => {
  console.error('[backend:dev] failed to spawn python:', err.message)
  console.error('[backend:dev] did you run `npm run setup:py`?')
  process.exit(1)
})

child.on('exit', (code) => process.exit(code ?? 0))
