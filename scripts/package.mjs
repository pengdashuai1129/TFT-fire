import { spawnSync } from 'node:child_process'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')
const desktopDir = join(root, 'apps', 'desktop')

// Keep first-time packaging working on networks where GitHub/CDN downloads stall.
const env = { ...process.env }
env.ELECTRON_BUILDER_BINARIES_MIRROR ||= 'https://npmmirror.com/mirrors/electron-builder-binaries/'
env.ELECTRON_MIRROR ||= 'https://npmmirror.com/mirrors/electron/'

function run(command, args, cwd) {
  const result = spawnSync(command, args, { cwd, env, stdio: 'inherit' })
  if (result.status !== 0) process.exit(result.status ?? 1)
}

run(
  process.execPath,
  [join(root, 'node_modules', 'electron-vite', 'bin', 'electron-vite.js'), 'build'],
  desktopDir
)
run(process.execPath, [join(root, 'scripts', 'build-sidecar.mjs')], root)
run(
  process.execPath,
  [
    join(root, 'node_modules', 'electron-builder', 'cli.js'),
    '--win',
    'nsis',
    '--config',
    'electron-builder.yml',
  ],
  desktopDir
)
