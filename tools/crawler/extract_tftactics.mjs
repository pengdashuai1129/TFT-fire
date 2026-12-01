import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { parse } from 'acorn'

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..')
const PAGE = 'https://tftactics.gg/tierlist/team-comps/'
const ORIGIN = 'https://tftactics.gg'

function arg(name, fallback) {
  const index = process.argv.indexOf(`--${name}`)
  return index >= 0 && process.argv[index + 1] ? process.argv[index + 1] : fallback
}

async function fetchText(url) {
  const response = await fetch(url, {
    headers: { 'User-Agent': 'TFT-fire/0.1 (+https://github.com/pengdashuai1129/TFT-fire)' },
  })
  if (!response.ok) throw new Error(`fetch ${url}: HTTP ${response.status}`)
  return response.text()
}

function literalValue(node) {
  if (!node) return undefined
  switch (node.type) {
    case 'Literal':
      return node.value
    case 'TemplateLiteral':
      return node.expressions.length === 0 ? node.quasis[0].value.cooked : undefined
    case 'UnaryExpression': {
      if (
        node.operator === '-' &&
        node.argument.type === 'Literal' &&
        typeof node.argument.value === 'number'
      ) {
        return -node.argument.value
      }
      // Minified booleans: !0 / !1.
      if (node.operator === '!') {
        const value = literalValue(node.argument)
        return typeof value === 'boolean' ? !value : undefined
      }
      if (node.operator === 'void') return null
      return undefined
    }
    case 'ArrayExpression': {
      const result = []
      for (const element of node.elements) {
        if (!element) return undefined
        const value = literalValue(element)
        if (value === undefined) return undefined
        result.push(value)
      }
      return result
    }
    case 'ObjectExpression': {
      const result = {}
      for (const property of node.properties) {
        if (property.type !== 'Property' || property.computed) return undefined
        const key =
          property.key.type === 'Identifier'
            ? property.key.name
            : property.key.type === 'Literal'
              ? String(property.key.value)
              : undefined
        if (key === undefined) return undefined
        const value = literalValue(property.value)
        if (value === undefined) return undefined
        result[key] = value
      }
      return result
    }
    default:
      return undefined
  }
}

function walk(node, visit) {
  if (!node || typeof node !== 'object') return
  if (typeof node.type === 'string') visit(node)
  for (const key of Object.keys(node)) {
    const value = node[key]
    if (Array.isArray(value)) {
      for (const item of value) {
        if (item && typeof item === 'object') walk(item, visit)
      }
    } else if (value && typeof value === 'object' && typeof value.type === 'string') {
      walk(value, visit)
    }
  }
}

function slug(text) {
  return String(text)
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '_')
    .replace(/^_+|_+$/g, '')
}

async function main() {
  const outRoot = arg('out', 'data/kb/dev/set-19')
  const setNumber = Number(arg('set', '19'))
  const bundleArg = arg('bundle', null)

  let bundleUrl
  let bundle
  if (bundleArg) {
    bundleUrl = bundleArg
    bundle = bundleArg.startsWith('http')
      ? await fetchText(bundleArg)
      : readFileSync(bundleArg, 'utf8')
  } else {
    const page = await fetchText(PAGE)
    const match = page.match(/src="([^"]*\/static\/js\/main\.[^"]+\.js)"/)
    if (!match) throw new Error('cannot find tftactics main bundle in page')
    bundleUrl = match[1].startsWith('http') ? match[1] : `${ORIGIN}${match[1]}`
    bundle = await fetchText(bundleUrl)
  }

  const ast = parse(bundle, { ecmaVersion: 'latest', sourceType: 'script' })
  const found = new Map()

  const collectComp = (value) => {
    if (
      !value ||
      typeof value !== 'object' ||
      typeof value.name !== 'string' ||
      !Array.isArray(value.set) ||
      typeof value.tier !== 'number' ||
      !Array.isArray(value.characters)
    ) {
      return
    }
    if (!value.set.map(Number).includes(setNumber)) return
    const key = `${value.name}|${value.set.join(',')}`
    if (found.has(key)) return
    found.set(key, {
      id: `${slug(value.name)}-s${setNumber}`,
      name: value.name,
      name_ch: value.name_ch ?? null,
      tier: value.tier,
      tier_up: Boolean(value.tier_up),
      tier_down: Boolean(value.tier_down),
      playstyle: value.playstyle ?? null,
      description: value.description ?? null,
      traits: value.traits ?? [],
      synergy: value.synergy ?? [],
      characters: value.characters ?? [],
      carrousel: value.carrousel ?? [],
      mid: value.mid ?? [],
      replacements: value.replacements ?? [],
      set: value.set,
    })
  }

  walk(ast, (node) => {
    // The set data is embedded as JSON.parse('[...]') string literals.
    if (
      node.type === 'CallExpression' &&
      node.callee?.type === 'MemberExpression' &&
      node.callee.object?.name === 'JSON' &&
      node.callee.property?.name === 'parse' &&
      node.arguments.length === 1 &&
      node.arguments[0].type === 'Literal' &&
      typeof node.arguments[0].value === 'string'
    ) {
      try {
        const parsed = JSON.parse(node.arguments[0].value)
        if (Array.isArray(parsed)) parsed.forEach(collectComp)
      } catch {
        // not every JSON.parse blob is set data
      }
      return
    }

    if (node.type === 'ObjectExpression') {
      collectComp(literalValue(node))
    }
  })

  const comps = [...found.values()]
  if (comps.length === 0) throw new Error('no set comps extracted; bundle layout may have changed')

  const output = {
    schema_version: 1,
    set_number: setNumber,
    source: 'tftactics',
    source_url: bundleUrl,
    fetched_at: new Date().toISOString(),
    counts: { comps: comps.length, warnings: 0 },
    warnings: [],
    comps,
  }

  mkdirSync(outRoot, { recursive: true })
  const target = join(outRoot, 'tftactics_comps.json')
  writeFileSync(target, JSON.stringify(output, null, 2) + '\n', 'utf8')
  console.log(`tftactics set ${setNumber}: ${comps.length} comps -> ${target}`)
  for (const comp of comps.slice(0, 5)) {
    console.log(`  tier ${comp.tier} ${comp.name} (${comp.characters.length} units)`)
  }
}

main().catch((error) => {
  console.error(error)
  process.exit(1)
})
