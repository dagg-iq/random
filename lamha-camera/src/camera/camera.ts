import { clamp } from '../core/math';

export type Facing = 'environment' | 'user';
export type Quality = 'hd' | 'max';

// خصائص الكاميرا المتقدمة يدعمها Chrome على أندرويد، وليست في تعريفات TypeScript القياسية.
interface Range {
  min: number;
  max: number;
  step?: number;
}
interface Caps extends MediaTrackCapabilities {
  exposureMode?: string[];
  exposureTime?: Range;
  iso?: Range;
  zoom?: Range;
  torch?: boolean;
  focusMode?: string[];
}
interface Live extends MediaTrackSettings {
  exposureTime?: number;
  iso?: number;
  zoom?: number;
}

export class Camera {
  stream: MediaStream | null = null;
  caps: Caps = {};
  facing: Facing = 'environment';
  /** وقت التعريض الحالي بوحدة 100 ميكروثانية، عند تفعيل تجميد الحركة. */
  private exp = 0;
  private iso = 0;
  private busy = false;
  frozen = false;

  get track() {
    return this.stream?.getVideoTracks()[0] ?? null;
  }

  async open(video: HTMLVideoElement, facing: Facing, quality: Quality) {
    this.close();
    if (!navigator.mediaDevices?.getUserMedia) throw new DOMException('insecure', 'SecurityError');
    // إطار 4K الواحد 33 ميجابايت، فلا نطلبه إلا من جهاز يعلن ذاكرة كافية.
    const roomy = ((navigator as { deviceMemory?: number }).deviceMemory ?? 0) >= 8;
    const size = quality === 'max' ? { ...(roomy ? { w: 3840, h: 2160 } : { w: 2560, h: 1440 }), fps: 30 } : { w: 1920, h: 1080, fps: 60 };
    this.stream = await navigator.mediaDevices.getUserMedia({
      audio: false,
      video: {
        facingMode: { ideal: facing },
        width: { ideal: size.w },
        height: { ideal: size.h },
        // معدل أعلى = إطارات أكثر للاختيار منها، ووقت تعريض أقصر إجباريًا.
        frameRate: { ideal: size.fps },
      },
    });
    const track = this.track!;
    this.caps = (track.getCapabilities?.() ?? {}) as Caps;
    this.facing = (track.getSettings().facingMode as Facing | undefined) ?? facing;
    video.srcObject = this.stream;
    await video.play();
    if (this.caps.focusMode?.includes('continuous')) await this.apply({ focusMode: 'continuous' });
  }

  close() {
    this.stream?.getTracks().forEach((t) => t.stop());
    this.stream = null;
    this.frozen = false;
    this.caps = {};
  }

  private async apply(c: Record<string, unknown>): Promise<boolean> {
    try {
      await this.track?.applyConstraints({ advanced: [c as MediaTrackConstraintSet] });
      return true;
    } catch {
      return false;
    }
  }

  get canFreeze() {
    return !!(this.caps.exposureMode?.includes('manual') && this.caps.exposureTime && this.caps.iso);
  }

  /**
   * تجميد الحركة: سرعة غالق 1/500 أو أسرع، مع رفع ISO للتعويض.
   * الضبابية الناتجة عن تعريض طويل لا تصلحها أي معالجة لاحقة، فالأولى منعها.
   */
  async freeze(on: boolean): Promise<boolean> {
    if (!this.canFreeze) return false;
    if (!on) {
      this.frozen = false;
      return this.apply({ exposureMode: 'continuous' });
    }
    const s = this.track!.getSettings() as Live;
    const { exposureTime, iso } = this.caps;
    const e0 = s.exposureTime ?? 100;
    const i0 = s.iso ?? 200;
    this.exp = clamp(Math.min(e0, 20), exposureTime!.min, exposureTime!.max);
    this.iso = clamp((i0 * e0) / this.exp, iso!.min, iso!.max);
    this.frozen = await this.apply({ exposureMode: 'manual', exposureTime: this.exp, iso: this.iso });
    return this.frozen;
  }

  /** ضبط التعريض يدويًا بحسب الإضاءة المقيسة، مع إبقاء الغالق سريعًا. */
  async meter(luma: number) {
    if (!this.frozen || this.busy) return;
    const ev = Math.log2(0.42 / clamp(luma, 0.02, 0.98));
    if (Math.abs(ev) < 0.35) return;
    const { exposureTime, iso } = this.caps;
    const need = this.exp * this.iso * 2 ** (ev * 0.5);
    // الترتيب: غالق 1/500، ثم ISO، ثم التنازل حتى 1/250 كحد أخير.
    const lo = exposureTime!.min;
    let e = clamp(Math.min(20, need / iso!.min), lo, exposureTime!.max);
    const i = clamp(need / e, iso!.min, iso!.max);
    if (need / e > iso!.max) e = clamp(need / iso!.max, lo, Math.min(40, exposureTime!.max));
    if (Math.abs(e - this.exp) < 0.5 && Math.abs(i - this.iso) < 5) return;
    this.busy = true;
    this.exp = e;
    this.iso = i;
    await this.apply({ exposureMode: 'manual', exposureTime: e, iso: i });
    this.busy = false;
  }

  zoom(z: number) {
    return this.apply({ zoom: z });
  }

  torch(on: boolean) {
    return this.apply({ torch: on });
  }
}
