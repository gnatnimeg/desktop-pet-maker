/** What {{NAME}} is doing: drawn as one animated pixel-art state. */
export type PetMood = 'idle' | 'working' | 'success' | 'error' | 'roam'

/** How big {{NAME}} is drawn: 1.5, 2 or 3 CSS pixels to a sprite pixel. */
export type PetSize = 'small' | 'medium' | 'large'

declare module 'claude-code' {
  interface PluginState {
    '{{SLUG}}': {
      mood: PetMood
      size: PetSize
      isOn: boolean
    }
  }
}
