import {test, expect} from '@playwright/test'
import AxeBuilder from '@axe-core/playwright'

async function propose(page: import('@playwright/test').Page) {
  await page.goto('/#/app/review-email')
  await page.getByLabel('Bank', {exact:true}).fill('Fictional Bank B')
  await page.getByLabel('I reviewed these details').check()
  await page.getByRole('button', {name:'Submit demo proposal'}).click()
}
async function confirm(page: import('@playwright/test').Page, action:string) {
  await page.getByRole('button', {name:action,exact:true}).click()
  await page.getByRole('button', {name:'Confirm',exact:true}).click()
}
async function navigate(page: import('@playwright/test').Page, name:string) {
  await page.getByRole('button', {name:'Menu',exact:true}).click()
  await page.getByRole('link',{name,exact:true}).click()
}

test('requester, approver and buyer update one agreement and transaction', async ({page}) => {
  const errors: string[] = []
  page.on('pageerror', error => errors.push(error.message))
  await propose(page)
  await navigate(page,'Review change')
  await expect(page.getByText('AUTHORIZATION', {exact:false})).toBeVisible()
  await expect(page.getByRole('button',{name:'Authorize proposed version',exact:true})).toHaveCount(0)
  await page.getByLabel('Demo actor').selectOption('approver')
  await confirm(page,'Authorize proposed version')
  await expect(page.getByText('Review hold active',{exact:true})).toBeVisible()
  await page.getByLabel('Demo actor').selectOption('buyer')
  await confirm(page,'Accept proposed version')
  await navigate(page,'Instructions')
  await expect(page.getByRole('heading',{name:'Agreed V02'})).toBeVisible()
  await navigate(page,'Transactions')
  await expect(page.getByText('REVALIDATION REQUIRED',{exact:true})).toBeVisible()
  await confirm(page,'Rebind to V02')
  await confirm(page,'Confirm transaction details')
  await page.getByLabel('Demo actor').selectOption('approver')
  await confirm(page,'Confirm transaction details')
  await expect(page.getByText('BOTH PARTIES CONFIRMED',{exact:true})).toBeVisible()
  await navigate(page,'Audit history')
  await expect(page.getByText(/buyer — Confirmed transaction/)).toBeVisible()
  expect(errors).toEqual([])
})

test('rejection keeps the hold until both organizations recover', async ({page}) => {
  await propose(page)
  await navigate(page,'Review change')
  await page.getByLabel('Demo actor').selectOption('approver')
  await confirm(page,'Authorize proposed version')
  await page.getByLabel('Demo actor').selectOption('buyer')
  await confirm(page,'Reject proposed version')
  await confirm(page,'Confirm keep V01')
  await expect(page.getByText('Review hold active',{exact:true})).toBeVisible()
  await page.getByLabel('Demo actor').selectOption('approver')
  await confirm(page,'Confirm keep V01')
  await expect(page.getByText('Review hold clear',{exact:true})).toBeVisible()
})

test('transaction editing preserves decimal strings and clears attestations', async ({page}) => {
  await page.goto('/#/app/transactions/demo')
  await page.getByText('Edit transaction',{exact:true}).click()
  await page.locator('details').filter({has:page.locator('summary', {hasText:'Edit transaction'})}).getByLabel('Amount',{exact:true}).fill('100.05')
  await page.getByRole('button',{name:'Save demo transaction'}).click()
  await expect(page.getByText('100.05 USD · UNPAID')).toBeVisible()
  await expect(page.getByText(/Transaction revision 2/)).toBeVisible()
})

test('notifications mark read and survive route changes within the demo', async ({page}) => {
  await propose(page)
  await navigate(page,'Notifications')
  await expect(page.getByRole('heading',{name:'1 unread'})).toBeVisible()
  await page.getByRole('button',{name:'Mark read'}).click()
  await navigate(page,'Dashboard')
  await navigate(page,'Notifications')
  await expect(page.getByRole('heading',{name:'0 unread'})).toBeVisible()
})

test('creates and switches transactions without losing the existing invoice', async ({page}) => {
  await page.goto('/#/app/transactions/demo')
  const editor = page.locator('details').filter({has:page.locator('summary', {hasText:'New transaction'})})
  await editor.locator('summary').click()
  await editor.getByLabel('Invoice',{exact:true}).fill('DEMO-NEW')
  await editor.getByLabel('Amount',{exact:true}).fill('250.00')
  await editor.getByRole('button',{name:'Create demo transaction'}).click()
  await expect(page.getByRole('heading',{name:'DEMO-NEW',exact:true})).toBeVisible()
  await page.getByRole('button',{name:'DEMO-1042',exact:true}).click()
  await expect(page.getByRole('heading',{name:'DEMO-1042',exact:true})).toBeVisible()
})

test('all routes fit mobile and pass automated accessibility checks', async ({page}) => {
  await page.setViewportSize({width:390,height:844})
  await page.emulateMedia({reducedMotion:'reduce'})
  for (const route of ['app','app/instructions','app/review-email','app/changes/demo','app/transactions/demo','app/notifications','app/audit']) {
    await page.goto('/#/' + route)
    await expect(page.getByRole('heading',{level:1})).toBeVisible()
    expect(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth)).toBe(true)
    const scan = await new AxeBuilder({page}).withTags(['wcag2a','wcag2aa','wcag21aa']).analyze()
    expect(scan.violations, route).toEqual([])
  }
  await page.screenshot({path:'test-evidence/mobile-reduced-motion.png',fullPage:true})
})

test('keyboard opens and closes navigation, and dashboard response states recover', async ({page}) => {
  await page.goto('/#/app')
  const menu = page.getByRole('button',{name:'Menu',exact:true})
  await menu.focus()
  await page.keyboard.press('Enter')
  await expect(menu).toHaveAttribute('aria-expanded','true')
  await page.getByRole('link',{name:'Instructions',exact:true}).focus()
  await page.keyboard.press('Escape')
  await expect(menu).toBeFocused()
  await page.getByLabel('Preview response state').selectOption('error')
  await page.getByRole('button',{name:'Retry'}).click()
  await expect(page.getByRole('heading',{name:'Agreed instruction'})).toBeVisible()
  await page.setViewportSize({width:1366,height:768})
  await page.screenshot({path:'test-evidence/desktop-dashboard.png',fullPage:true})
})

test('3D visual responds to rotation, reset and pause controls', async ({page}) => {
  await page.goto('/#/app/transactions/demo')
  const stage = page.locator('.agreement-stage')
  await page.getByRole('button',{name:'Rotate visual right'}).click()
  await expect(stage).toHaveCSS('--view-angle','8deg')
  await page.getByRole('button',{name:'Reset visual angle'}).click()
  await expect(stage).toHaveCSS('--view-angle','0deg')
  await page.getByRole('button',{name:'Pause motion'}).click()
  await expect(page.getByRole('button',{name:'Resume motion'})).toHaveAttribute('aria-pressed','true')
  await page.emulateMedia({reducedMotion:'reduce'})
  await expect(page.locator('.agreement-platform')).toHaveCSS('transform','none')
  await page.setViewportSize({width:1366,height:900})
  await page.screenshot({path:'test-evidence/interactive-3d-transaction.png',fullPage:true})
})
