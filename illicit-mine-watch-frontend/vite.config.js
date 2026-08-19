import { defineConfig } from 'vite'

export default defineConfig({
  // ... existing configuration
  server: {
    allowedHosts: [
      'disobey-expedited-stinging.ngrok-free.dev'
    ]
  }
})