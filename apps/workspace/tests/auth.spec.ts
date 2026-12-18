import {test, expect} from '@playwright/test'

for (const status of [200,401,403]) {
  test('sign-in handles identity HTTP ' + status, async ({page}) => {
    const payload = Buffer.from(JSON.stringify({sub:'00000000-0000-4000-8000-000000000001',exp:Math.floor(Date.now()/1000)+3600})).toString('base64url')
    const token = 'eyJhbGciOiJIUzI1NiJ9.' + payload + '.test'
    await page.route('**/auth/v1/token**', route => route.fulfill({json:{
      access_token:token,refresh_token:'test-refresh',expires_in:3600,token_type:'bearer',
      user:{id:'00000000-0000-4000-8000-000000000001',aud:'authenticated',role:'authenticated',email:'exporter@example.test',app_metadata:{},user_metadata:{},created_at:'2026-12-18T00:00:00Z'},
    }}))
    await page.route('http://127.0.0.1:8000/me', route => route.fulfill({status,json:status === 200 ?
      {id:'sample-user',organization_id:'sample-org',organization_type:'EXPORTER',display_name:'Sample Company'} :
      {error:{code:'ACCESS_ERROR',message:'Access error'}}}))
    await page.route('**/auth/v1/logout**', route => route.fulfill({status:204}))
    await page.goto('/#/login')
    await page.getByLabel('Email',{exact:true}).fill('exporter@example.test')
    await page.getByLabel('Password',{exact:true}).fill('fictional-password')
    await page.getByRole('button',{name:'Show password'}).click()
    await expect(page.getByLabel('Password',{exact:true})).toHaveAttribute('type','text')
    await page.getByRole('button',{name:'Hide password'}).click()
    await expect(page.getByLabel('Password',{exact:true})).toHaveAttribute('type','password')
    await page.getByRole('button',{name:'Sign in',exact:true}).click()
    if (status === 200) {
      await expect(page.getByText('Sample Company',{exact:true})).toBeVisible()
      await page.getByRole('link',{name:'Open workspace',exact:true}).click()
      await expect(page.getByRole('heading',{name:'Sample Company',exact:true})).toBeVisible()
      await page.getByRole('link',{name:'Manage session'}).click()
      await page.getByRole('button',{name:'Sign out',exact:true}).click()
      await expect(page.getByText('You signed out.')).toBeVisible()
    } else if (status === 401) {
      await expect(page.getByText('Please sign in again.',{exact:true})).toBeVisible()
    } else {
      await expect(page.getByRole('heading',{name:'Workspace access denied'})).toBeVisible()
      await page.getByRole('button',{name:'Use a different account'}).click()
      await expect(page.getByLabel('Email',{exact:true})).toBeVisible()
    }
  })
}
