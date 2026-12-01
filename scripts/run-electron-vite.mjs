import { spawn } from 'node:child_process'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const desktopDir = join(root, 'apps', 'desktop')
const cli = join(root, 'node_modules', 'electron-vite', 'bin', 'electron-vite.js')

// Some IDE/agent shells export ELECTRON_RUN_AS_NODE=1, which turns Electron
// into plain Node and breaks require('electron'). Strip it for the child.
const env = { ...process.env }
delete env.ELECTRON_RUN_AS_NODE

const child = spawn(process.execPath, [cli, ...process.argv.slice(2)], {
  cwd: desktopDir,
  env,
  stdio: 'inherit',
})

child.on('error', (err) => {
  console.error('[electron-vite]', err)
  process.exit(1)
})

child.on('exit', (code, signal) => {
  process.exit(code ?? (signal ? 1 : 0))
})
