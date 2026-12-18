import {defineConfig} from '@playwright/test'
export default defineConfig({
  testDir:'./baseline-tests',
  workers:1,
  use:{baseURL:'http://localhost:5175',launchOptions:{executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'}},
  webServer:{command:'node ../../node_modules/vite/bin/vite.js ../.. --port 5175 --strictPort',url:'http://localhost:5175',reuseExistingServer:false},
})
