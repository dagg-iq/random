import type { Box } from '../core/body';
import { clamp } from '../core/math';
import { align, type Field, type Gray } from './align';
import { analyze } from './tone';

export type Look = 'natural' | 'vivid' | 'cinema' | 'mono';
export const LOOKS: Look[] = ['natural', 'vivid', 'cinema', 'mono'];
export const MAX_NEIGHBORS = 6;

// الصف الأول في النسيج هو أعلى الصورة، بينما أسفل اللوحة هو الصف الأول في WebGL، لذا يُقلب المخرج النهائي.
const vert = (flip: boolean) => `#version 300 es
out vec2 uv;
void main(){ vec2 p=vec2((gl_VertexID<<1)&2, gl_VertexID&2); uv=${flip ? 'vec2(p.x,1.-p.y)' : 'p'}; gl_Position=vec4(p*2.-1.,0,1); }`;

/*
 * دمج متعدد الإطارات: كل إطار مجاور يُزاح ليطابق المرجع، ثم يساهم بقدر تشابهه معه.
 * الخلفية الثابتة تُرشَّح من التشويش، وما تحرّك أو انحجب يبقى من إطار المرجع وحده فلا تظهر أشباح.
 */
const MERGE = `#version 300 es
precision highp float; precision highp sampler2DArray;
in vec2 uv; out vec4 o;
uniform sampler2D ref; uniform sampler2D nb[${MAX_NEIGHBORS}]; uniform sampler2DArray field;
uniform int count; uniform vec2 px; uniform vec2 fieldScale; uniform float noise;
vec3 box(sampler2D s, vec2 p){
  vec3 c=texture(s,p).rgb*4.;
  c+=(texture(s,p+vec2(px.x,0)).rgb+texture(s,p-vec2(px.x,0)).rgb+texture(s,p+vec2(0,px.y)).rgb+texture(s,p-vec2(0,px.y)).rgb)*2.;
  c+=texture(s,p+px).rgb+texture(s,p-px).rgb+texture(s,p+vec2(px.x,-px.y)).rgb+texture(s,p+vec2(-px.x,px.y)).rgb;
  return c/16.;
}
void add(sampler2D s, int i, vec3 r, vec3 rb, inout vec3 acc, inout float w){
  vec2 off=texture(field,vec3(uv*fieldScale,float(i))).rg*px;
  vec2 p=uv+off;
  if(p.x<0.||p.y<0.||p.x>1.||p.y>1.) return;
  vec3 d=box(s,p)-rb;
  float e=dot(d,d)/3.;
  float n2=noise*noise;
  float k=1.-e/(e+n2*1.2);
  k*=1.-smoothstep(n2*6.,n2*24.+1e-6,e);
  acc+=texture(s,p).rgb*k; w+=k;
}
void main(){
  vec3 r=texture(ref,uv).rgb; vec3 rb=box(ref,uv); vec3 acc=r; float w=1.;
  ${Array.from({ length: MAX_NEIGHBORS }, (_, i) => `if(count>${i}) add(nb[${i}],${i},r,rb,acc,w);`).join('\n  ')}
  o=vec4(acc/w, w/float(count+1));
}`;

const FINISH = `#version 300 es
precision highp float;
in vec2 uv; out vec4 o;
uniform sampler2D img; uniform vec2 px; uniform float black,white,gammaK,shadow,sharp,noise,lod; uniform vec3 wb; uniform int look;
const vec3 L=vec3(.2126,.7152,.0722);
float lum(vec2 p){ return dot(texture(img,p).rgb,L); }
float soft(vec2 p){ // تنعيم المستوى المصغر لإخفاء حدود البكسلات الكبيرة
  vec2 q=px*exp2(lod)*.75; float s=0.;
  for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) s+=dot(textureLod(img,p+vec2(x,y)*q,lod).rgb,L)*(x==0&&y==0?4.:(x==0||y==0?2.:1.));
  return s/16.;
}
void main(){
  vec4 t=texture(img,uv); vec3 c=t.rgb; float l=dot(c,L);
  // شحذ بمقياسين على الإضاءة فقط، بلا هالات حول الحواف
  float n=0.,lo=l,hi=l,f=0.;
  for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){
    if(x==0&&y==0) continue;
    float v=lum(uv+vec2(x,y)*px); lo=min(lo,v); hi=max(hi,v); n+=v*((x==0||y==0)?2.:1.);
  }
  n=(n+l*4.)/16.;
  f=(lum(uv+vec2(2.5,0)*px)+lum(uv-vec2(2.5,0)*px)+lum(uv+vec2(0,2.5)*px)+lum(uv-vec2(0,2.5)*px)+n*2.)/6.;
  float edge=hi-lo;
  // المناطق الملساء لا تُشحذ، وإلا ظهر تشويشها
  float gate=smoothstep(noise*1.5,noise*5.+.02,edge);
  float d=(l-n)*1.05*sharp+(l-f)*.42*sharp;
  float ls=clamp(l+d*gate,lo-.02,hi+.02);
  float base=soft(uv);
  ls+=clamp((l-base)*(look==2?.2:.13),-.07,.07)*smoothstep(.02,.15,l)*(1.-smoothstep(.85,1.,l));
  c+=ls-l;
  c*=wb;
  c=clamp((c-black)/(white-black),0.,1.25);
  float y0=max(dot(c,L),1e-4);
  float g=gammaK*mix(shadow,1.,smoothstep(.08,.55,base));
  float y1=pow(min(y0,1.),g);
  // منحنى S خفيف يعيد العمق بعد التفتيح
  float amt=look==0?.1:(look==1?.17:.22);
  y1=mix(y1,y1*y1*(3.-2.*y1),amt);
  c*=y1/y0;
  float mx=max(c.r,max(c.g,c.b)),mn=min(c.r,min(c.g,c.b)),sat=(mx-mn)/max(mx,1e-4);
  // حيوية: ترفع الألوان الباهتة وتحمي البشرة والألوان المشبعة
  float skin=smoothstep(0.,.12,c.r-c.g)*smoothstep(0.,.05,c.g-c.b);
  float vib=look==0?.12:(look==1?.34:(look==2?-.12:-1.));
  float s=look==3?0.:1.+vib*(1.-sat)*(vib>0.?1.-.6*skin:1.);
  float yy=dot(c,L);
  c=mix(vec3(yy),c,s);
  if(look==2) c+=mix(vec3(-.012,.008,.03),vec3(.03,.01,-.022),smoothstep(.15,.75,yy))*(1.-abs(2.*yy-1.)*.5);
  // ضغط ناعم للإضاءات العالية بدل قصّها
  float over=max(c.r,max(c.g,c.b));
  if(over>1.) c=mix(c/over,vec3(1.),clamp((over-1.)*.6,0.,.6));
  o=vec4(clamp(c,0.,1.),1);
}`;

/** يُستدعى بين الدفعات: يتنازل عن المعالج، ويتوقف ما دام أحد يتحرك أمام الكاميرا. */
export type Gate = () => Promise<void>;

class Gl {
  readonly canvas = new OffscreenCanvas(2, 2);
  readonly gl: WebGL2RenderingContext;
  readonly half: boolean;
  private merge: WebGLProgram;
  private finish: WebGLProgram;

  constructor() {
    const gl = this.canvas.getContext('webgl2', { alpha: false, antialias: false, preserveDrawingBuffer: true });
    if (!gl) throw new Error('WebGL2 غير متاح');
    this.gl = gl;
    this.half = !!(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float'));
    this.merge = this.program(MERGE, false);
    this.finish = this.program(FINISH, true);
    gl.bindVertexArray(gl.createVertexArray());
  }

  private program(frag: string, flip: boolean) {
    const { gl } = this;
    const p = gl.createProgram()!;
    for (const [type, src] of [[gl.VERTEX_SHADER, vert(flip)], [gl.FRAGMENT_SHADER, frag]] as const) {
      const s = gl.createShader(type)!;
      gl.shaderSource(s, src);
      gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(s) ?? 'shader');
      gl.attachShader(p, s);
    }
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p) ?? 'link');
    return p;
  }

  private tex(target: number, min: number) {
    const { gl } = this;
    const t = gl.createTexture()!;
    gl.bindTexture(target, t);
    gl.texParameteri(target, gl.TEXTURE_MIN_FILTER, min);
    gl.texParameteri(target, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(target, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(target, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return t;
  }

  /**
   * يرسم شرائح أفقية بدل رسم الصورة دفعة واحدة. معالج الرسوميات لا يقاطع عملية بدأها،
   * فرسم كامل الصورة كان يجمّد كشف القفز أكثر من ثانية على الأجهزة البطيئة وتضيع قفزة.
   */
  private async draw(w: number, h: number, gate: Gate) {
    const { gl } = this;
    let rows = 24;
    for (let y = 0; y < h; ) {
      await gate();
      const t = performance.now();
      const n = Math.min(rows, h - y);
      gl.enable(gl.SCISSOR_TEST);
      gl.scissor(0, y, w, n);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
      gl.disable(gl.SCISSOR_TEST);
      await this.done();
      y += n;
      // نحو 12 مللي ثانية لكل شريحة مهما كانت سرعة الجهاز.
      rows = Math.round(clamp((n * 12) / Math.max(1, performance.now() - t), 8, rows * 3));
    }
  }

  /** ينتظر انتهاء ما أُرسل إلى معالج الرسوميات فعلًا. */
  private async done() {
    const { gl } = this;
    const f = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
    gl.flush();
    if (!f) return;
    const until = performance.now() + 4000;
    while (gl.clientWaitSync(f, 0, 0) === gl.TIMEOUT_EXPIRED && performance.now() < until) await new Promise((r) => setTimeout(r, 1));
    gl.deleteSync(f);
  }

  async run(
    gate: Gate,
    ref: ImageBitmap,
    nbs: readonly ImageBitmap[],
    fields: readonly Field[],
    scale: number,
    u: { noise: number; sharp: number; look: Look; tone: ReturnType<typeof analyze> },
  ) {
    const { gl, canvas } = this;
    const { width: w, height: h } = ref;
    if (Math.max(w, h) > gl.getParameter(gl.MAX_TEXTURE_SIZE)) throw new Error('الصورة أكبر من حد المعالج');
    const made: WebGLTexture[] = [];
    const load = (b: ImageBitmap, unit: number) => {
      gl.activeTexture(gl.TEXTURE0 + unit);
      made.push(this.tex(gl.TEXTURE_2D, gl.LINEAR));
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, gl.RGBA, gl.UNSIGNED_BYTE, b);
    };
    canvas.width = w;
    canvas.height = h;
    gl.viewport(0, 0, w, h);

    load(ref, 0);
    for (let i = 0; i < nbs.length; i++) {
      await gate();
      load(nbs[i], i + 1);
    }
    const P = this.merge;
    gl.useProgram(P);
    const loc = (n: string) => gl.getUniformLocation(P, n);
    gl.uniform1i(loc('ref'), 0);
    // كل وحدة غير مستخدمة يجب أن تشير إلى نسيج صالح من النوع نفسه.
    gl.uniform1iv(loc('nb'), Array.from({ length: MAX_NEIGHBORS }, (_, i) => (i < nbs.length ? i + 1 : 0)));
    const FU = MAX_NEIGHBORS + 1;
    gl.activeTexture(gl.TEXTURE0 + FU);
    made.push(this.tex(gl.TEXTURE_2D_ARRAY, gl.LINEAR));
    const [cols, rows] = fields.length ? [fields[0].cols, fields[0].rows] : [1, 1];
    const data = new Float32Array(cols * rows * 2 * Math.max(1, fields.length));
    // المحاذاة حُسبت على نسخة مصغرة، فتُضرب في المقياس لتصبح ببكسلات الصورة الكاملة.
    fields.forEach((f, i) => f.v.forEach((x, j) => (data[i * cols * rows * 2 + j] = x * scale)));
    gl.texImage3D(gl.TEXTURE_2D_ARRAY, 0, gl.RG16F, cols, rows, Math.max(1, fields.length), 0, gl.RG, gl.FLOAT, data);
    gl.uniform1i(loc('field'), FU);
    gl.uniform2f(loc('fieldScale'), w / scale / (cols * 32), h / scale / (rows * 32));
    gl.uniform1i(loc('count'), nbs.length);
    gl.uniform2f(loc('px'), 1 / w, 1 / h);
    gl.uniform1f(loc('noise'), u.noise);

    const IU = FU + 1;
    gl.activeTexture(gl.TEXTURE0 + IU);
    const mid = this.tex(gl.TEXTURE_2D, gl.LINEAR_MIPMAP_LINEAR);
    made.push(mid);
    const levels = Math.floor(Math.log2(Math.max(w, h))) + 1;
    gl.texStorage2D(gl.TEXTURE_2D, levels, this.half ? gl.RGBA16F : gl.RGBA8, w, h);
    const fb = gl.createFramebuffer();
    gl.bindFramebuffer(gl.FRAMEBUFFER, fb);
    gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, mid, 0);
    await this.draw(w, h, gate);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.generateMipmap(gl.TEXTURE_2D);

    const F = this.finish;
    gl.useProgram(F);
    const set = (n: string, v: number) => gl.uniform1f(gl.getUniformLocation(F, n), v);
    gl.uniform1i(gl.getUniformLocation(F, 'img'), IU);
    gl.uniform2f(gl.getUniformLocation(F, 'px'), 1 / w, 1 / h);
    set('black', u.tone.black);
    set('white', u.tone.white);
    set('gammaK', u.tone.gamma);
    set('shadow', u.tone.shadow);
    set('sharp', u.sharp);
    set('noise', u.noise);
    set('lod', Math.max(2, Math.log2(Math.max(w, h) / 90)));
    gl.uniform3fv(gl.getUniformLocation(F, 'wb'), u.tone.wb);
    gl.uniform1i(gl.getUniformLocation(F, 'look'), LOOKS.indexOf(u.look));
    await this.draw(w, h, gate);

    gl.deleteFramebuffer(fb);
    made.forEach((t) => gl.deleteTexture(t));
    const err = gl.getError();
    if (err) throw new Error(`WebGL ${err}`);
  }
}

let shared: Gl | null = null;

const small = new OffscreenCanvas(1, 1);
const sctx = small.getContext('2d', { willReadFrequently: true })!;

function pixels(b: ImageBitmap, w: number, h: number) {
  small.width = w;
  small.height = h;
  sctx.imageSmoothingQuality = 'medium';
  sctx.drawImage(b, 0, 0, w, h);
  return sctx.getImageData(0, 0, w, h).data;
}

function gray(b: ImageBitmap, w: number, h: number): Gray {
  const px = pixels(b, w, h);
  const d = new Float32Array(w * h);
  for (let i = 0; i < d.length; i++) d[i] = 0.299 * px[i * 4] + 0.587 * px[i * 4 + 1] + 0.114 * px[i * 4 + 2];
  return { d, w, h };
}

export interface EnhanceOptions {
  look: Look;
  subject: Box | null;
}

export async function enhance(ref: ImageBitmap, neighbors: readonly ImageBitmap[], o: EnhanceOptions, gate: Gate): Promise<Blob> {
  if (!shared || shared.gl.isContextLost()) shared = new Gl();
  const nbs = neighbors.slice(0, MAX_NEIGHBORS);
  // نصف الدقة حتى 1080p، وأقل من ذلك لصور 4K.
  const scale = Math.max(2, Math.ceil(Math.max(ref.width, ref.height) / 1000));
  const gw = Math.round(ref.width / scale);
  const gh = Math.round(ref.height / scale);
  const g0 = gray(ref, gw, gh);
  const t0 = performance.now();
  const fields: Field[] = [];
  for (const b of nbs) {
    await gate();
    fields.push(align(g0, gray(b, gw, gh)));
  }
  const t1 = performance.now();

  // التصغير يخفض التشويش بمقدار المقياس تقريبًا، والفرق بين إطارين يضاعف تباينه.
  const res = fields.length ? Math.min(...fields.map((f) => f.residual)) : 1.5;
  const noise = clamp((res * 1.25 * scale) / 1.41 / 255, 0.006, 0.06);
  const k = 240 / Math.max(ref.width, ref.height);
  const tw = Math.round(ref.width * k);
  const th = Math.round(ref.height * k);
  const tone = analyze(pixels(ref, tw, th), tw, th, o.subject);
  const after = noise / Math.sqrt(1 + nbs.length * 0.6);
  await shared.run(gate, ref, nbs, fields, scale, {
    noise,
    sharp: clamp(1.15 - after * 14, 0.45, 1.05),
    look: o.look,
    tone,
  });
  const t2 = performance.now();
  await gate();
  const blob = await shared.canvas.convertToBlob({ type: 'image/jpeg', quality: 0.95 });
  console.debug(`[لمحة] محاذاة ${nbs.length} إطارات ${Math.round(t1 - t0)}ms، GPU ${Math.round(t2 - t1)}ms، ترميز ${Math.round(performance.now() - t2)}ms، تشويش ${(noise * 255).toFixed(1)}`);
  return blob;
}
