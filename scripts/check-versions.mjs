import { readFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const root = join(dirname(fileURLToPath(import.meta.url)), '..')

function readJson(path) {
  return JSON.parse(readFileSync(path, 'utf8'))
}

const rootVersion = readJson(join(root, 'package.json')).version
const desktopVersion = readJson(join(root, 'apps', 'desktop', 'package.json')).version
const pyproject = readFileSync(join(root, 'services', 'core', 'pyproject.toml'), 'utf8')
const coreVersion = pyproject.match(/^version\s*=\s*"([^"]+)"/m)?.[1]

const versions = {
  'package.json': rootVersion,
  'apps/desktop/package.json': desktopVersion,
  'services/core/pyproject.toml': coreVersion ?? '(missing)',
}

const unique = new Set(Object.values(versions))
if (unique.size !== 1) {
  console.error('version mismatch (root package.json is the single source):')
  for (const [file, version] of Object.entries(versions)) {
    console.error(`  ${file}: ${version}`)
  }
  process.exit(1)
}

console.log(`versions ok: ${rootVersion}`)
