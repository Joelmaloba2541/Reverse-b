import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      '/lite': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
      // Print-friendly single document (backend-rendered HTML/PDF).
      '/documents': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
})
