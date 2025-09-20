import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      '/api/metrics': {
        target: 'http://localhost:8081',
        changeOrigin: true,
        rewrite: p => p.replace(/^\/api\/metrics/, '')
      },
      '/api/gatekeeper': {
        target: 'http://localhost:8082',
        changeOrigin: true,
        rewrite: p => p.replace(/^\/api\/gatekeeper/, '')
      },
      '/api/bayes': {
        target: 'http://localhost:8083',
        changeOrigin: true,
        rewrite: p => p.replace(/^\/api\/bayes/, '')
      },
      '/api/finance': {
        target: 'http://localhost:8085',
        changeOrigin: true,
        rewrite: p => p.replace(/^\/api\/finance/, '')
      },
      '/api/venue': {
        target: 'http://localhost:8086',
        changeOrigin: true,
        rewrite: p => p.replace(/^\/api\/venue/, '')
      }
    }
  },
  build: {
    outDir: 'dist'
  }
})


