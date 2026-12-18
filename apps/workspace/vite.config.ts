import {defineConfig, loadEnv} from 'vite'
import tailwind from '@tailwindcss/vite'
export default defineConfig(({command, mode}) => {
  const env = loadEnv(mode, '.', 'VITE_')
  if (command === 'build' && (env.VITE_API_MODE ?? 'live') !== 'live') {
    throw new Error('Production bundles require VITE_API_MODE=live.')
  }
  return {plugins: [tailwind()]}
})
