import { spawnSync } from 'node:child_process'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')

const generated = spawnSync(process.execPath, [join(root, 'scripts', 'gen-protocol.mjs')], {
  cwd: root,
  stdio: 'inherit',
})
if (generated.status !== 0) process.exit(generated.status ?? 1)

// Content-based comparison avoids the "racily clean" false positive that
// `git status` reports right after the generator rewrites an identical file.
const diff = spawnSync('git', ['diff', '--exit-code', '--', 'packages/protocol'], {
  cwd: root,
  stdio: 'inherit',
})
if (diff.status !== 0) {
  console.error(
    'protocol: generated files differ from the committed version. Run `npm run protocol:gen`.'
  )
  process.exit(1)
}

const untracked = spawnSync(
  'git',
  ['ls-files', '--others', '--exclude-standard', '--', 'packages/protocol'],
  { cwd: root, encoding: 'utf8' }
)
if (untracked.status !== 0) process.exit(untracked.status ?? 1)
if (untracked.stdout.trim()) {
  console.error('protocol: untracked generated files:\n' + untracked.stdout)
  process.exit(1)
}

console.log('protocol: no drift')
