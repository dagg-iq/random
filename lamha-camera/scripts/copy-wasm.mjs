// ينسخ محرك MediaPipe من node_modules ليعمل التطبيق بلا إنترنت وبلا CDN خارجي.
import { cpSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('..', import.meta.url));
const from = `${root}node_modules/@mediapipe/tasks-vision/wasm/`;
const to = `${root}public/wasm/`;
mkdirSync(to, { recursive: true });
for (const f of ['vision_wasm_module_internal.js', 'vision_wasm_module_internal.wasm']) cpSync(from + f, to + f);
