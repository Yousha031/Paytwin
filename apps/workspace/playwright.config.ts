import {defineConfig} from '@playwright/test'

export default defineConfig({
  testDir:'./tests',
  testMatch:'**/*.spec.ts',
  workers:1,
  use:{
    baseURL:'http://localhost:5174',
    launchOptions:{executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'},
    trace:'retain-on-failure',
  },
  webServer:{
    command:'npm run dev',
    url:'http://localhost:5174',
    reuseExistingServer:false,
    env:{VITE_API_MODE:'live',VITE_API_BASE_URL:'http://127.0.0.1:8000'},
  },
})
