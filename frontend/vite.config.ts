import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5174,
    // Send /api requests to FastAPI, so the browser only talks to one origin.
    // changeOrigin must stay false: the backend checks that Origin matches Host.
    proxy: { '/api': { target: 'http://127.0.0.1:8001', changeOrigin: false } },
  },
})
