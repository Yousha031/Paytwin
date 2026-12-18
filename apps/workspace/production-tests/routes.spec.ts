import {test,expect} from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'
import {writeFileSync} from 'node:fs'

test('production deep links require sign-in and the welcome remains accessible', async ({page}) => {
  const errors:string[] = []
  page.on('pageerror', error => errors.push(error.message))
  await page.addInitScript(() => {
    const metrics = {lcp:0,cls:0}
    Object.assign(window,{paytwinMetrics:metrics})
    new PerformanceObserver(list => {
      for (const item of list.getEntries()) metrics.lcp = item.startTime
    }).observe({type:'largest-contentful-paint',buffered:true})
    new PerformanceObserver(list => {
      for (const item of list.getEntries()) {
        const shift = item as PerformanceEntry & {hadRecentInput:boolean;value:number}
        if (!shift.hadRecentInput) metrics.cls += shift.value
      }
    }).observe({type:'layout-shift',buffered:true})
  })
  await page.goto('/#/app/transactions/demo')
  await expect(page.getByRole('heading',{name:'Sign in to continue'})).toBeVisible()
  await expect(page.getByText('Frontend demo · Fictional data',{exact:false})).toHaveCount(0)
  await page.goto('/#/')
  await page.setViewportSize({width:390,height:844})
  await page.emulateMedia({reducedMotion:'reduce'})
  await expect(page.getByRole('heading',{level:1})).toBeVisible()
  await expect(page.getByRole('link',{name:'Explore frontend demo'})).toHaveCount(0)
  expect((await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze()).violations).toEqual([])
  expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
  await page.screenshot({path:'test-evidence/production-mobile-welcome.png',fullPage:true})
  const metrics = await page.evaluate(() => (window as Window & {paytwinMetrics?:unknown}).paytwinMetrics)
  writeFileSync('test-evidence/local-performance.json',JSON.stringify({setup:'Edge headless, localhost production build, 390x844, reduced motion, no network or CPU throttling',metrics},null,2))
  expect(errors).toEqual([])
})
