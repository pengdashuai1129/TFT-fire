import { z } from 'zod'

export const CONFIG_SCHEMA_VERSION = 1

export const CaptureConfigSchema = z.object({
  fps: z.number().min(1).max(10).default(2),
  sourceId: z.string().nullable().default(null),
})

export const OverlayConfigSchema = z.object({
  visible: z.boolean().default(true),
})

export const KbConfigSchema = z.object({
  manifestUrl: z.string().url().nullable().default(null),
  checkIntervalMinutes: z.number().min(5).max(1440).default(30),
  autoUpdate: z.boolean().default(true),
})

export const AppConfigSchema = z.object({
  schemaVersion: z.number().int().min(0).default(CONFIG_SCHEMA_VERSION),
  capture: CaptureConfigSchema.default({ fps: 2, sourceId: null }),
  overlay: OverlayConfigSchema.default({ visible: true }),
  kb: KbConfigSchema.default({ manifestUrl: null, checkIntervalMinutes: 30, autoUpdate: true }),
})

export type AppConfig = z.infer<typeof AppConfigSchema>
export type CaptureConfig = z.infer<typeof CaptureConfigSchema>
