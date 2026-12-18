import {test,expect} from '@playwright/test'
test('original welcome and launch interaction still work', async ({page}) => {
  const errors:string[] = []
  page.on('pageerror', error => errors.push(error.message))
  await page.goto('/')
  await page.getByRole('button',{name:'Launch interactive demo'}).click()
  await expect(page.getByRole('button',{name:'Submit proposed V02'})).toBeVisible()
  await page.screenshot({path:'test-evidence/original-desktop.png',fullPage:true})
  await page.getByRole('button',{name:'Submit proposed V02'}).click()
  await expect(page.getByRole('button',{name:'Submit proposed V02'})).toHaveCount(0)
  expect(errors).toEqual([])
})
