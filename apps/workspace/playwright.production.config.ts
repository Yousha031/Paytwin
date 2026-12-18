import {defineConfig} from '@playwright/test'
export default defineConfig({
  testDir:'./production-tests',
  workers:1,
  use:{baseURL:'http://localhost:4174',launchOptions:{executablePath:'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'}},
  webServer:{command:'npm run preview',url:'http://localhost:4174',reuseExistingServer:false},
})
