import type { FaceInfo, MomentEvent } from './types';

/** يلتقط عندما يبتسم كل من في الكادر وعيونهم مفتوحة، ثم ينتظر زوال الابتسامة قبل لقطة أخرى. */
export class SmileDetector {
  private since = 0;
  private fired = false;
  private readyAt = 0;

  reset() {
    this.since = 0;
    this.fired = false;
  }

  push(t: number, faces: readonly FaceInfo[]): MomentEvent | null {
    const good = faces.length > 0 && faces.every((f) => f.smile > 0.5 && f.eyes > 0.5);
    if (!good) {
      this.since = 0;
      if (!faces.length || faces.some((f) => f.smile < 0.3)) this.fired = false;
      return null;
    }
    this.since ||= t;
    if (this.fired || t < this.readyAt || t - this.since < 220) return null;
    this.fired = true;
    this.readyAt = t + 2500;
    return { kind: 'smile', t, person: -1, confidence: 0.8 };
  }
}
