import { resolve } from 'node:path'
import react from '@vitejs/plugin-react'
import { defineConfig, externalizeDepsPlugin } from 'electron-vite'
import type { Plugin } from 'vite'

const protocolAlias = {
  '@tft-fire/protocol': resolve(__dirname, '../../packages/protocol/src/index.ts'),
}

const PROD_CSP = [
  "default-src 'self'",
  "script-src 'self'",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self' data:",
  "connect-src 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "frame-ancestors 'none'",
].join('; ')

// Vite's dev client and React refresh use inline scripts and a local WebSocket.
const DEV_CSP = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline' http://localhost:*",
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data:",
  "font-src 'self' data:",
  "connect-src 'self' ws://localhost:* http://localhost:*",
  "object-src 'none'",
].join('; ')

function cspPlugin(): Plugin {
  return {
    name: 'tft-fire-csp',
    transformIndexHtml(html, ctx) {
      const policy = ctx.server ? DEV_CSP : PROD_CSP
      return html.replace(
        '<head>',
        `<head>\n    <meta http-equiv="Content-Security-Policy" content="${policy}" />`
      )
    },
  }
}

export default defineConfig({
  main: {
    plugins: [externalizeDepsPlugin({ exclude: ['@tft-fire/protocol'] })],
    resolve: { alias: protocolAlias },
  },
  preload: {
    plugins: [externalizeDepsPlugin({ exclude: ['@tft-fire/protocol'] })],
    resolve: { alias: protocolAlias },
  },
  renderer: {
    resolve: { alias: protocolAlias },
    plugins: [react(), cspPlugin()],
    build: {
      rollupOptions: {
        input: {
          index: resolve(__dirname, 'src/renderer/index.html'),
          overlay: resolve(__dirname, 'src/renderer/overlay.html'),
        },
      },
    },
  },
})
