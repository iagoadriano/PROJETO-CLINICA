import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    allowedHosts: [
      '5173-iumm6bcpyrfmlj31kgu90-222646c0.manusvm.computer',
      '.manusvm.computer'
    ]
  }
})
