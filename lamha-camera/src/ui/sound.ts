/** أصوات مولّدة برمجيًا وإرشاد صوتي: من يقفز يقف بعيدًا ولا يرى الشاشة. */
export class Sound {
  private ctx: AudioContext | null = null;
  voice = true;
  beeps = true;

  /** يجب أن يُستدعى من ضغطة المستخدم، وإلا منع المتصفح الصوت. */
  unlock() {
    try {
      this.ctx ??= new AudioContext();
      void this.ctx.resume();
    } catch {
      this.ctx = null;
    }
  }

  private tone(f: number, at: number, len: number, gain = 0.25) {
    const c = this.ctx;
    if (!c || !this.beeps) return;
    const o = c.createOscillator();
    const g = c.createGain();
    o.frequency.value = f;
    o.type = 'triangle';
    const t = c.currentTime + at;
    g.gain.setValueAtTime(0, t);
    g.gain.linearRampToValueAtTime(gain, t + 0.008);
    g.gain.exponentialRampToValueAtTime(0.001, t + len);
    o.connect(g).connect(c.destination);
    o.start(t);
    o.stop(t + len);
  }

  shutter() {
    this.tone(1750, 0, 0.05, 0.4);
    this.tone(2350, 0.06, 0.09, 0.4);
  }

  ready() {
    this.tone(660, 0, 0.12);
    this.tone(990, 0.13, 0.22);
  }

  say(text: string) {
    const s = window.speechSynthesis;
    if (!this.voice || !s) return;
    const v = s.getVoices().find((x) => x.lang.toLowerCase().startsWith('ar'));
    // بلا صوت عربي على الجهاز يكون النطق غير مفهوم، فنكتفي بالنغمات.
    if (!v) return;
    s.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.voice = v;
    u.lang = v.lang;
    s.speak(u);
  }
}
