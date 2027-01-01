import { defineConfig } from 'vite';
import basicSsl from '@vitejs/plugin-basic-ssl';

// PHONE=1 يشغّل HTTPS محليًا: المتصفحات لا تفتح الكاميرا على الجوال إلا عبر HTTPS.
export default defineConfig({
  base: './',
  plugins: process.env.PHONE ? [basicSsl()] : [],
  worker: { format: 'es' },
  build: { target: 'es2022', chunkSizeWarningLimit: 800 },
  optimizeDeps: { exclude: ['@mediapipe/tasks-vision'] },
});
