import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// base './' lets the built app work from any folder or website address
export default defineConfig({
  base: './',
  plugins: [react()],
})
