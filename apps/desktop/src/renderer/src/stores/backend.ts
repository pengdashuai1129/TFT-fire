import { useEffect } from 'react'
import { create } from 'zustand'
import type { BackendStatus } from '@tft-fire/protocol'

interface BackendStore {
  status: BackendStatus
  setStatus: (status: BackendStatus) => void
  refresh: () => Promise<void>
}

export const useBackendStore = create<BackendStore>((set) => ({
  status: { state: 'starting' },
  setStatus: (status) => set({ status }),
  refresh: async () => {
    const status = await window.tftfire.getBackendStatus()
    set({ status })
  },
}))

/** Subscribe a renderer window to main-process backend status events. */
export function useBackendBridge(): void {
  const setStatus = useBackendStore((state) => state.setStatus)

  useEffect(() => {
    void useBackendStore.getState().refresh()
    return window.tftfire.onBackendStatus(setStatus)
  }, [setStatus])
}
