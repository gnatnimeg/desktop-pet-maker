import type { PetMood, PetSize } from '../types'

export declare const STATES: readonly PetMood[]
/** CSS pixels per sprite pixel. */
export declare const SIZES: Record<PetSize, number>
/** The drawing's size in sprite pixels. */
export declare const CANVAS: { w: number; h: number }
/** One state's SVG document, `scale` CSS pixels to a sprite pixel. */
export declare function petSvg(state: PetMood, scale?: number): string
